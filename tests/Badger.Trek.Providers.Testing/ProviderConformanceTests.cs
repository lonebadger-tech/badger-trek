using Badger.Trek.Core;
using Badger.Trek.Core.Configuration;
using Badger.Trek.Core.Engine;
using Badger.Trek.Core.Project;
using Badger.Trek.Core.Providers;
using Xunit;

namespace Badger.Trek.Providers.Testing;

/// <summary>Vendor SQL the conformance tests need. Each provider's test project supplies one.</summary>
public interface IConformanceDialect
{
    string CreateTable(string name);

    string DropTable(string name);

    /// <summary>A statement that fails at execution time.</summary>
    string Failing { get; }

    /// <summary>A repeatable object definition (e.g. CREATE OR ALTER VIEW) that selects <paramref name="value"/>.</summary>
    string Repeatable(string name, int value);

    /// <summary>A script that raises an error unless table <paramref name="name"/> exists.</summary>
    string VerifyTableExists(string name);
}

/// <summary>A live database for one test, dropped on dispose.</summary>
public interface IConformanceDatabase : IAsyncDisposable
{
    DeploymentEnvironment Profile { get; }
}

/// <summary>
/// Behaviour every provider must have. A new vendor is "done" when a subclass of this passes against a real
/// server (typically a Testcontainers fixture). Tests skip when the server cannot be started.
/// </summary>
public abstract class ProviderConformanceTests
{
    protected abstract IDatabaseProvider Provider { get; }

    protected abstract IConformanceDialect Dialect { get; }

    /// <summary>Returns null when no server is available (tests are skipped).</summary>
    protected abstract Task<IConformanceDatabase?> CreateDatabaseAsync();

    [SkippableFact]
    public async Task Deploy_revert_redeploy_is_certified_and_fingerprints_match()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"), Dialect.VerifyTableExists("t1"));
        project.Change("t2", Dialect.CreateTable("t2"), Dialect.DropTable("t2"));

        await using (var e = await EngineAsync(db, project))
        {
            Assert.Equal(["t1", "t2"], (await e.Engine.DeployAsync(new DeployOptions())).Deployed);
        }

        string? head;
        string? fingerprint;
        await using (var e = await EngineAsync(db, project))
        {
            var verify = await e.Engine.VerifyAsync();
            Assert.True(verify.Ok, string.Join("\n", verify.Problems));
            Assert.True(verify.Status.Certified);
            head = verify.Status.DatabaseHeadChainId;
            fingerprint = verify.LiveFingerprint;
            Assert.Equal(project.Load(Provider.Id).HeadChainId, head);

            Assert.Equal(["t2", "t1"], (await e.Engine.RevertAsync(new RevertOptions { All = true })).Reverted);
            Assert.Equal(["t1", "t2"], (await e.Engine.DeployAsync(new DeployOptions())).Deployed);

            var again = await e.Engine.VerifyAsync();
            Assert.Equal(head, again.Status.DatabaseHeadChainId);
            Assert.Equal(fingerprint, again.LiveFingerprint);
        }
    }

    [SkippableFact]
    public async Task Failed_change_leaves_no_trace_when_ddl_is_transactional()
    {
        await using var db = await RequireDatabaseAsync();
        Skip.IfNot(Provider.Capabilities.TransactionalDdl, "provider has no transactional DDL");
        using var project = NewProject();
        project.Change("good", Dialect.CreateTable("good"), Dialect.DropTable("good"));
        project.Change("bad", Dialect.CreateTable("partial") + "\n" + Dialect.Failing, Dialect.DropTable("partial"));

        await using var e = await EngineAsync(db, project);
        await Assert.ThrowsAsync<MigrationException>(() => e.Engine.DeployAsync(new DeployOptions()));

        var status = await e.Engine.StatusAsync();
        Assert.Equal(["good"], status.Applied.Select(a => a.Name));
        Assert.Equal(MigrationEventKind.Fail, (await e.Engine.LogAsync(1))[0].Kind);

        // "partial" must not exist: deploying a fixed change that creates it again succeeds.
        project.Write("changes/bad/deploy.sql", Dialect.CreateTable("partial"));
        await using var e2 = await EngineAsync(db, project);
        Assert.Equal(["bad"], (await e2.Engine.DeployAsync(new DeployOptions())).Deployed);
    }

    [SkippableFact]
    public async Task Revert_works_from_stored_scripts_after_the_change_left_the_working_copy()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("keep", Dialect.CreateTable("keep"), Dialect.DropTable("keep"));
        project.Change("gone", Dialect.CreateTable("gone"), Dialect.DropTable("gone"));
        await using (var e = await EngineAsync(db, project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
        }

        project.DeleteChange("gone");
        project.WritePlan("keep\n");
        await using (var e = await EngineAsync(db, project))
        {
            Assert.Equal(["gone"], (await e.Engine.StatusAsync()).Orphans.Select(o => o.Name));
            Assert.Equal(["gone"], (await e.Engine.RevertAsync(new RevertOptions { To = "keep" })).Reverted);
            Assert.True((await e.Engine.StatusAsync()).UpToDate);
        }
    }

    [SkippableFact]
    public async Task Deploy_lock_blocks_a_concurrent_deployer()
    {
        await using var db = await RequireDatabaseAsync();
        Skip.IfNot(Provider.Capabilities.SupportsDeployLock, "provider has no deploy lock");
        await using var first = await Provider.OpenSessionAsync(db.Profile, SessionContext.Empty, CancellationToken.None);
        await using var second = await Provider.OpenSessionAsync(db.Profile, SessionContext.Empty, CancellationToken.None);

        var held = await Provider.Lock.AcquireAsync(first, db.Profile.StateSchema, TimeSpan.FromSeconds(5), CancellationToken.None);
        var ex = await Assert.ThrowsAsync<MigrationException>(() => Provider.Lock.AcquireAsync(second, db.Profile.StateSchema, TimeSpan.FromSeconds(1), CancellationToken.None));
        Assert.Contains("deploy lock", ex.Message, StringComparison.Ordinal);

        await held.DisposeAsync();
        await using var acquired = await Provider.Lock.AcquireAsync(second, db.Profile.StateSchema, TimeSpan.FromSeconds(5), CancellationToken.None);
    }

    [SkippableFact]
    public async Task Verify_detects_changes_made_outside_badger()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"));
        await using var e = await EngineAsync(db, project);
        await e.Engine.DeployAsync(new DeployOptions());

        await e.Session.ExecuteAsync(Dialect.CreateTable("hotfix"), null, CancellationToken.None);

        var result = await e.Engine.VerifyAsync();
        Assert.True(result.Drifted);
        Assert.False(result.Ok);
    }

    [SkippableFact]
    public async Task Repeatables_are_applied_and_reapplied_on_change()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"));
        project.Repeatable("views/v1.sql", Dialect.Repeatable("v1", 1));

        await using (var e = await EngineAsync(db, project))
        {
            Assert.Equal(["views/v1.sql"], (await e.Engine.DeployAsync(new DeployOptions())).Repeatables);
            Assert.Empty((await e.Engine.DeployAsync(new DeployOptions())).Repeatables);
        }

        project.Repeatable("views/v1.sql", Dialect.Repeatable("v1", 2));
        await using (var e = await EngineAsync(db, project))
        {
            Assert.Equal(["views/v1.sql"], (await e.Engine.DeployAsync(new DeployOptions())).Repeatables);
        }
    }

    [SkippableFact]
    public async Task Diff_schema_names_the_objects_changed_outside_badger()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"));
        await using var e = await EngineAsync(db, project);
        await e.Engine.DeployAsync(new DeployOptions());

        await e.Session.ExecuteAsync(Dialect.CreateTable("hotfix"), null, CancellationToken.None);

        var recorded = (await e.Engine.GetRecordedSchemaAsync())!.Dump;
        var live = await e.Engine.CaptureSchemaAsync();
        var differences = SchemaDiff.Compare(Provider.Schema.Parse(recorded), Provider.Schema.Parse(live));
        Assert.NotEmpty(differences);
        Assert.All(differences, d => Assert.Equal(SchemaDifferenceKind.Added, d.Kind));
        Assert.All(differences, d => Assert.Contains("hotfix", d.Key, StringComparison.OrdinalIgnoreCase));
        Assert.Empty(SchemaDiff.Compare(Provider.Schema.Parse(recorded), Provider.Schema.Parse(recorded)));
    }

    [SkippableFact]
    public async Task Repair_accepts_an_edited_revert_script_and_recertifies()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"));
        project.Change("t2", Dialect.CreateTable("t2"), Dialect.Failing);
        await using (var e = await EngineAsync(db, project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
        }

        project.Write($"{MigrationProject.ChangesFolder}/t2/{MigrationProject.RevertFile}", Dialect.DropTable("t2"));
        await using (var e = await EngineAsync(db, project))
        {
            Assert.False((await e.Engine.StatusAsync()).UpToDate);
            var result = await e.Engine.RepairAsync(new RepairOptions { Names = ["t2"] });
            Assert.Equal([MigrationProject.RevertFile], result.Repaired.Single().Scripts);

            var status = await e.Engine.StatusAsync();
            Assert.True(status.UpToDate);
            Assert.True(status.Certified);
            Assert.Equal(project.Load(Provider.Id).HeadChainId, status.DatabaseHeadChainId);
            Assert.Equal(["t2", "t1"], (await e.Engine.RevertAsync(new RevertOptions { All = true })).Reverted);
        }
    }

    [SkippableFact]
    public async Task Verify_ignores_objects_outside_the_environments_scope()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"));
        var scoped = db.Profile with { Scope = new SchemaScope([], ["other_app*", "*.other_app*"]) };
        await using var e = await EngineAsync(db, project, scoped);
        await e.Engine.DeployAsync(new DeployOptions());

        await e.Session.ExecuteAsync(Dialect.CreateTable("other_app_orders"), null, CancellationToken.None);
        var result = await e.Engine.VerifyAsync();
        Assert.False(result.Drifted);
        Assert.True(result.Ok);
        Assert.DoesNotContain("other_app_orders", await e.Engine.CaptureSchemaAsync(), StringComparison.OrdinalIgnoreCase);

        await e.Session.ExecuteAsync(Dialect.CreateTable("hotfix"), null, CancellationToken.None);
        Assert.True((await e.Engine.VerifyAsync()).Drifted);

        // Only the project's own table is in scope: the hotfix table is no longer drift once the fingerprint is recorded again.
        var only = db.Profile with { Scope = new SchemaScope(["t1", "*.t1"], []) };
        await using var e2 = await EngineAsync(db, project, only);
        await e2.Engine.DeployAsync(new DeployOptions());
        Assert.False((await e2.Engine.VerifyAsync()).Drifted);
        Assert.Contains("t1", await e2.Engine.CaptureSchemaAsync(), StringComparison.OrdinalIgnoreCase);
        Assert.DoesNotContain("hotfix", await e2.Engine.CaptureSchemaAsync(), StringComparison.OrdinalIgnoreCase);
    }

    [SkippableFact]
    public async Task Deploy_after_a_revert_restores_a_repeatable_object_the_revert_dropped()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), $"DROP VIEW v1;\n{Dialect.DropTable("t1")}");
        project.Repeatable("views/v1.sql", Dialect.Repeatable("v1", 1));
        await using var e = await EngineAsync(db, project);
        await e.Engine.DeployAsync(new DeployOptions());
        var before = await e.Engine.CaptureSchemaAsync();

        await e.Engine.RevertAsync(new RevertOptions { All = true });
        Assert.NotEqual(before, await e.Engine.CaptureSchemaAsync());

        var result = await e.Engine.DeployAsync(new DeployOptions());
        Assert.Equal(["views/v1.sql"], result.Repeatables);
        Assert.Equal(before, await e.Engine.CaptureSchemaAsync());
        Assert.Empty((await e.Engine.DeployAsync(new DeployOptions())).Repeatables);
    }

    [SkippableFact]
    public async Task Repeatable_revert_restores_the_previous_definition()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"));
        project.Repeatable("views/v1.sql", Dialect.Repeatable("v1", 1));
        string first;
        await using (var e = await EngineAsync(db, project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
            first = await e.Engine.CaptureSchemaAsync();
            await Assert.ThrowsAsync<MigrationException>(() => e.Engine.RevertAsync(new RevertOptions { Repeatables = ["views/v1.sql"] }));
        }

        project.Repeatable("views/v1.sql", Dialect.Repeatable("v1", 2));
        await using (var e = await EngineAsync(db, project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
            Assert.NotEqual(first, await e.Engine.CaptureSchemaAsync());

            var result = await e.Engine.RevertAsync(new RevertOptions { Repeatables = ["views/v1.sql"] });
            Assert.Equal(["views/v1.sql"], result.Repeatables);
            Assert.Equal(first, await e.Engine.CaptureSchemaAsync());
            Assert.True((await e.Engine.VerifyAsync()).Ok);
            Assert.Equal(["views/v1.sql"], (await e.Engine.DeployAsync(new DeployOptions { DryRun = true })).Repeatables);
        }
    }

    [SkippableFact]
    public async Task A_bsm_journal_stops_trek_until_the_suggested_script_moves_it()
    {
        await using var db = await RequireDatabaseAsync();
        using var project = NewProject();
        project.Change("t1", Dialect.CreateTable("t1"), Dialect.DropTable("t1"), Dialect.VerifyTableExists("t1"));
        project.Change("t2", Dialect.CreateTable("t2"), Dialect.DropTable("t2"));

        // Badger SQL Migrate 0.3.0 kept the same journal under state schema "bsm".
        var legacy = db.Profile with { StateSchema = MigrationEngine.LegacyStateSchema };
        await using (var e = await EngineAsync(db, project, legacy))
        {
            Assert.Equal(["t1", "t2"], (await e.Engine.DeployAsync(new DeployOptions())).Deployed);
        }

        await using (var e = await EngineAsync(db, project))
        {
            var stopped = await Assert.ThrowsAsync<MigrationException>(() => e.Engine.StatusAsync());
            Assert.Contains("Badger SQL Migrate journal", stopped.Message, StringComparison.Ordinal);
            await Assert.ThrowsAsync<MigrationException>(() => e.Engine.DeployAsync(new DeployOptions()));
            Assert.False(await Provider.StateStore.ExistsAsync(e.Session, db.Profile.StateSchema, CancellationToken.None));

            await e.Session.ExecuteAsync(Provider.StateStore.MoveScript(MigrationEngine.LegacyStateSchema, db.Profile.StateSchema), null, CancellationToken.None);
        }

        await using (var e = await EngineAsync(db, project))
        {
            Assert.False(await Provider.StateStore.ExistsAsync(e.Session, MigrationEngine.LegacyStateSchema, CancellationToken.None));
            var verify = await e.Engine.VerifyAsync();
            Assert.True(verify.Ok, string.Join("\n", verify.Problems));
            Assert.True(verify.Status.UpToDate);
            Assert.True(verify.Status.Certified);
            Assert.Contains(await e.Engine.LogAsync(10), ev => ev.Kind == MigrationEventKind.Deploy && ev.Name == "t2");
            Assert.Equal(["t2"], (await e.Engine.RevertAsync(new RevertOptions { To = "t1" })).Reverted);
        }
    }

    private async Task<IConformanceDatabase> RequireDatabaseAsync()
    {
        var db = await CreateDatabaseAsync();
        Skip.If(db is null, "No database server available for conformance tests.");
        return db!;
    }

    private static ConformanceProject NewProject() => new();

    private async Task<EngineHandle> EngineAsync(IConformanceDatabase db, ConformanceProject project, DeploymentEnvironment? profile = null)
    {
        profile ??= db.Profile;
        var session = await Provider.OpenSessionAsync(profile, SessionContext.Empty, CancellationToken.None);
        var engine = new MigrationEngine(project.Load(Provider.Id), Provider, profile, session, new Actor("conformance", "test", "0.0.0"));
        return new EngineHandle(engine, session);
    }

    private sealed record EngineHandle(MigrationEngine Engine, IDatabaseSession Session) : IAsyncDisposable
    {
        public ValueTask DisposeAsync() => Session.DisposeAsync();
    }

    private sealed class ConformanceProject : IDisposable
    {
        public string Root { get; } = Path.Combine(Path.GetTempPath(), "trek-conformance", Guid.NewGuid().ToString("N"));

        public ConformanceProject()
        {
            Directory.CreateDirectory(Path.Combine(Root, MigrationProject.ChangesFolder));
            File.WriteAllText(Path.Combine(Root, "trek.plan"), string.Empty);
        }

        public void Change(string name, string deploy, string revert, string? verify = null)
        {
            var dir = Path.Combine(Root, MigrationProject.ChangesFolder, name);
            Directory.CreateDirectory(dir);
            File.WriteAllText(Path.Combine(dir, MigrationProject.DeployFile), deploy);
            File.WriteAllText(Path.Combine(dir, MigrationProject.RevertFile), revert);
            if (verify is not null)
            {
                File.WriteAllText(Path.Combine(dir, MigrationProject.VerifyFile), verify);
            }

            File.AppendAllText(Path.Combine(Root, "trek.plan"), name + "\n");
        }

        public void Repeatable(string name, string script)
        {
            var path = Path.Combine(Root, MigrationProject.RepeatableFolder, name);
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            File.WriteAllText(path, script);
        }

        public void Write(string relative, string text) => File.WriteAllText(Path.Combine(Root, relative), text);

        public void WritePlan(string text) => File.WriteAllText(Path.Combine(Root, "trek.plan"), text);

        public void DeleteChange(string name) => Directory.Delete(Path.Combine(Root, MigrationProject.ChangesFolder, name), true);

        public MigrationProject Load(string providerId) => MigrationProject.Load(Root, providerId);

        public void Dispose()
        {
            try
            {
                Directory.Delete(Root, true);
            }
            catch (IOException)
            {
            }
        }
    }
}
