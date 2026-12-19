using Badger.Trek.Core.Configuration;
using Badger.Trek.Core.Engine;
using Badger.Trek.Core.Providers;

namespace Badger.Trek.Core.Tests;

public sealed class EngineTests : IDisposable
{
    private readonly TestProject project = new();
    private readonly FakeDatabase db = new();
    private readonly FakeProvider provider = new();

    public void Dispose() => project.Dispose();

    private MigrationEngine Engine(OrderingPolicy ordering = OrderingPolicy.Dependency, IReadOnlyDictionary<string, string>? vars = null, FakeProvider? p = null) =>
        new(project.Load(), p ?? provider, new DeploymentEnvironment { Name = "test", Ordering = ordering }, new FakeSession(db), new Actor("tester", "host", "1.0"), variableOverrides: vars);

    [Fact]
    public async Task Deploys_pending_changes_in_plan_order_and_is_certified()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b [a]", "CREATE B", "DROP B");

        var result = await Engine().DeployAsync(new DeployOptions());
        var status = await Engine().StatusAsync();

        Assert.Equal(["a", "b"], result.Deployed);
        Assert.Equal(["A", "B"], db.Objects.Order());
        Assert.True(status.UpToDate);
        Assert.True(status.Certified);
        Assert.Equal(project.Load().HeadChainId, status.DatabaseHeadChainId);
        Assert.Equal(1, provider.LocksTaken);
        Assert.Single(db.Snapshots);
    }

    [Fact]
    public async Task Second_deploy_is_a_no_op()
    {
        project.Change("a", "CREATE A", "DROP A");
        await Engine().DeployAsync(new DeployOptions());
        var executed = db.Executed.Count;

        var result = await Engine().DeployAsync(new DeployOptions());

        Assert.Empty(result.Deployed);
        Assert.Equal(executed, db.Executed.Count);
    }

    [Fact]
    public async Task Deploy_to_target_and_tag()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B").Change("c", "CREATE C", "DROP C");
        File.AppendAllText(Path.Combine(project.Root, "trek.plan"), "");
        project.WritePlan("a\nb\n@v1\nc\n");

        Assert.Equal(["a"], (await Engine().DeployAsync(new DeployOptions { To = "a" })).Deployed);
        Assert.Equal(["b"], (await Engine().DeployAsync(new DeployOptions { To = "@v1" })).Deployed);
        Assert.Equal(["c"], (await Engine().DeployAsync(new DeployOptions())).Deployed);
    }

    [Fact]
    public async Task Dry_run_changes_nothing()
    {
        project.Change("a", "CREATE A", "DROP A");
        var result = await Engine().DeployAsync(new DeployOptions { DryRun = true });

        Assert.Equal(["a"], result.Deployed);
        Assert.Empty(db.Objects);
        Assert.False(db.StateCreated);
        Assert.Equal(0, provider.LocksTaken);
    }

    [Fact]
    public async Task Failed_change_rolls_back_and_records_failure()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B\n;\nFAIL", "DROP B");

        var ex = await Assert.ThrowsAsync<MigrationException>(() => Engine().DeployAsync(new DeployOptions()));

        Assert.Contains("b (deploy) failed", ex.Message, StringComparison.Ordinal);
        Assert.Equal(["A"], db.Objects);
        Assert.Equal(["a"], db.Changes.Select(c => c.Name));
        Assert.Equal(MigrationEventKind.Fail, db.Events[^1].Kind);
    }

    [Fact]
    public async Task Failed_verify_script_rolls_back_the_deploy()
    {
        project.Change("a", "CREATE A", "DROP A", verify: "FAIL");

        await Assert.ThrowsAsync<MigrationException>(() => Engine().DeployAsync(new DeployOptions()));

        Assert.Empty(db.Objects);
        Assert.Empty(db.Changes);
    }

    [Fact]
    public async Task Revert_uses_scripts_stored_in_the_database_even_after_the_change_is_gone()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B");
        await Engine().DeployAsync(new DeployOptions());

        // Another branch: change b no longer exists in the working copy.
        project.DeleteChange("b");
        project.WritePlan("a\n");

        var status = await Engine().StatusAsync();
        Assert.Equal(["b"], status.Orphans.Select(o => o.Name));

        var result = await Engine().RevertAsync(new RevertOptions { To = "a" });

        Assert.Equal(["b"], result.Reverted);
        Assert.Equal(["A"], db.Objects);
    }

    [Fact]
    public async Task Revert_last_and_all_in_reverse_deploy_order()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B").Change("c", "CREATE C", "DROP C");
        await Engine().DeployAsync(new DeployOptions());

        Assert.Equal(["c"], (await Engine().RevertAsync(new RevertOptions { Last = 1 })).Reverted);
        Assert.Equal(["b", "a"], (await Engine().RevertAsync(new RevertOptions { All = true })).Reverted);
        Assert.Empty(db.Objects);
        Assert.Empty(db.Changes);
    }

    [Fact]
    public async Task Revert_then_redeploy_gives_the_same_certificate_and_fingerprint()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B");
        await Engine().DeployAsync(new DeployOptions());
        var head = (await Engine().StatusAsync()).DatabaseHeadChainId;
        var fingerprint = db.Snapshots[^1].Fingerprint;

        await Engine().RevertAsync(new RevertOptions { To = "a" });
        await Engine().DeployAsync(new DeployOptions());

        Assert.Equal(head, (await Engine().StatusAsync()).DatabaseHeadChainId);
        Assert.Equal(fingerprint, db.Snapshots[^1].Fingerprint);
    }

    [Fact]
    public async Task Irreversible_changes_block_revert()
    {
        project.Change("a !irreversible", "CREATE A");
        await Engine().DeployAsync(new DeployOptions());

        var ex = await Assert.ThrowsAsync<MigrationException>(() => Engine().RevertAsync(new RevertOptions { All = true }));
        Assert.Contains("irreversible", ex.Message, StringComparison.Ordinal);
        Assert.Equal(["A"], db.Objects);
    }

    [Fact]
    public async Task Missing_revert_without_irreversible_flag_is_a_project_problem()
    {
        project.Change("a", "CREATE A");
        Assert.Contains(project.Load().Problems, p => p.Contains("no revert.sql", StringComparison.Ordinal));
        await Assert.ThrowsAsync<MigrationException>(() => Engine().DeployAsync(new DeployOptions()));
    }

    [Fact]
    public async Task Editing_a_deployed_change_is_refused()
    {
        project.Change("a", "CREATE A", "DROP A");
        await Engine().DeployAsync(new DeployOptions());
        project.Write("changes/a/deploy.sql", "CREATE A2");

        var status = await Engine().StatusAsync();
        Assert.Equal(ChangeState.HashMismatch, status.Changes[0].State);
        var ex = await Assert.ThrowsAsync<MigrationException>(() => Engine().DeployAsync(new DeployOptions()));
        Assert.Contains("edited after they were deployed", ex.Message, StringComparison.Ordinal);
    }

    /// <summary>
    /// Bob deployed his change to the shared dev DB; then Alice's change was merged above his in the plan.
    /// Dependency ordering applies it (flagged out of order); strict ordering refuses.
    /// </summary>
    [Fact]
    public async Task Out_of_order_changes_follow_the_ordering_policy()
    {
        project.Change("base", "CREATE BASE", "DROP BASE").Change("bob", "CREATE BOB", "DROP BOB");
        await Engine().DeployAsync(new DeployOptions());

        project.Change("alice", "CREATE ALICE", "DROP ALICE");
        project.WritePlan("base\nalice\nbob\n");

        var strict = await Assert.ThrowsAsync<MigrationException>(() => Engine(OrderingPolicy.Strict).DeployAsync(new DeployOptions()));
        Assert.Contains("strict ordering", strict.Message, StringComparison.Ordinal);

        var result = await Engine().DeployAsync(new DeployOptions());
        Assert.Equal(["alice"], result.Deployed);

        var status = await Engine().StatusAsync();
        Assert.True(status.UpToDate);
        Assert.False(status.Certified);
        Assert.True(db.Changes.Single(c => c.Name == "alice").AppliedOutOfOrder);

        // A fresh database (e.g. production) receives exact plan order and is certified.
        var fresh = new FakeDatabase();
        var prod = new MigrationEngine(project.Load(), provider, new DeploymentEnvironment { Name = "prod", Ordering = OrderingPolicy.Strict }, new FakeSession(fresh), new Actor("ci", "ci", "1.0"));
        await prod.DeployAsync(new DeployOptions());
        Assert.True((await prod.StatusAsync()).Certified);
    }

    [Fact]
    public async Task Variables_are_substituted_but_not_hashed()
    {
        project.Change("a", "CREATE $(Name)", "DROP $(Name)");
        var hash = project.Load().HeadChainId;

        await Engine(vars: new Dictionary<string, string> { ["Name"] = "Custom" }).DeployAsync(new DeployOptions());

        Assert.Equal(["Custom"], db.Objects);
        Assert.Equal(hash, project.Load().HeadChainId);
    }

    [Fact]
    public async Task Missing_variable_is_an_error()
    {
        project.Change("a", "CREATE $(Name)", "DROP $(Name)");
        var ex = await Assert.ThrowsAsync<MigrationException>(() => Engine().DeployAsync(new DeployOptions()));
        Assert.Contains("$(Name)", ex.Message, StringComparison.Ordinal);
    }

    [Fact]
    public async Task Lint_errors_block_deploy()
    {
        project.Change("a", "CREATE A LINT-ERROR", "DROP A");
        var ex = await Assert.ThrowsAsync<MigrationException>(() => Engine().DeployAsync(new DeployOptions()));
        Assert.Contains("Lint errors", ex.Message, StringComparison.Ordinal);
        Assert.Empty(db.Objects);
    }

    [Fact]
    public async Task Repeatables_apply_in_dependency_order_and_only_when_changed()
    {
        project.Change("a", "CREATE A", "DROP A")
            .Repeatable("views/b.sql", "-- trek:requires views/c.sql\nPRINT b")
            .Repeatable("views/c.sql", "PRINT c");

        var first = await Engine().DeployAsync(new DeployOptions());
        Assert.Equal(["views/c.sql", "views/b.sql"], first.Repeatables);

        Assert.Empty((await Engine().DeployAsync(new DeployOptions())).Repeatables);

        project.Repeatable("views/c.sql", "PRINT c2");
        var third = await Engine().DeployAsync(new DeployOptions());
        Assert.Equal(["views/c.sql"], third.Repeatables);
        Assert.Equal("PRINT c", db.Repeatables.Single(r => r.Name == "views/c.sql").PreviousScript);
    }

    [Fact]
    public async Task Verify_detects_schema_drift()
    {
        project.Change("a", "CREATE A", "DROP A");
        await Engine().DeployAsync(new DeployOptions());
        Assert.True((await Engine().VerifyAsync()).Ok);

        db.Objects.Add("HOTFIX");
        var result = await Engine().VerifyAsync();

        Assert.True(result.Drifted);
        Assert.Contains(result.Problems, p => p.Contains("schema drift", StringComparison.Ordinal));
    }

    [Fact]
    public async Task Baseline_records_without_executing()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B");

        var names = await Engine().BaselineAsync("a");

        Assert.Equal(["a"], names);
        Assert.Empty(db.Objects);
        Assert.True(db.Changes.Single().Baselined);
        Assert.Equal(["b"], (await Engine().DeployAsync(new DeployOptions())).Deployed);
        Assert.True((await Engine().StatusAsync()).Certified);
    }

    [Fact]
    public async Task Non_transactional_providers_record_after_success()
    {
        var mysqlLike = new FakeProvider { TransactionalDdl = false };
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B\n;\nFAIL", "DROP B");

        await Assert.ThrowsAsync<MigrationException>(() => Engine(p: mysqlLike).DeployAsync(new DeployOptions()));

        // Without transactional DDL the partial work stays; the change is not recorded so it can be fixed and re-run.
        Assert.Equal(["A", "B"], db.Objects.Order());
        Assert.Equal(["a"], db.Changes.Select(c => c.Name));
    }

    [Fact]
    public async Task Repair_records_edited_scripts_and_rechains_later_changes()
    {
        project.Change("a", "CREATE A", "FAIL").Change("b", "CREATE B", "DROP B").Change("c", "CREATE C", "DROP C");
        await Engine().DeployAsync(new DeployOptions());
        project.Write("changes/a/revert.sql", "DROP A");

        var status = await Engine().StatusAsync();
        Assert.False(status.Certified);
        Assert.Equal(["a"], status.Mismatched.Select(m => m.Change.Name));

        var dry = await Engine().RepairAsync(new RepairOptions { All = true, DryRun = true });
        Assert.Equal(["a"], dry.Repaired.Select(r => r.Name));
        Assert.DoesNotContain(db.Events, e => e.Kind == MigrationEventKind.Repair);

        var executed = db.Executed.Count;
        var result = await Engine().RepairAsync(new RepairOptions { Names = ["a"], Reason = "revert was wrong" });

        Assert.Equal(["revert.sql"], result.Repaired.Single().Scripts);
        Assert.Equal(executed, db.Executed.Count);
        var after = await Engine().StatusAsync();
        Assert.True(after.UpToDate);
        Assert.True(after.Certified);
        Assert.Equal(project.Load().Changes.Select(c => c.ChainId), db.Changes.OrderBy(c => c.Sequence).Select(c => c.ChainId));
        Assert.Contains(db.Events, e => e.Kind == MigrationEventKind.Repair && e.Name == "a" && e.Message!.Contains("revert was wrong", StringComparison.Ordinal));

        Assert.Equal(["c", "b", "a"], (await Engine().RevertAsync(new RevertOptions { All = true })).Reverted);
        Assert.Empty(db.Objects);
    }

    [Fact]
    public async Task Repair_refuses_pending_and_unknown_changes_and_skips_matching_ones()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B");
        await Engine().DeployAsync(new DeployOptions { To = "a" });

        await Assert.ThrowsAsync<MigrationException>(() => Engine().RepairAsync(new RepairOptions { Names = ["b"] }));
        await Assert.ThrowsAsync<MigrationException>(() => Engine().RepairAsync(new RepairOptions { Names = ["nope"] }));
        await Assert.ThrowsAsync<MigrationException>(() => Engine().RepairAsync(new RepairOptions()));
        Assert.Empty((await Engine().RepairAsync(new RepairOptions { Names = ["a"] })).Repaired);
    }

    [Fact]
    public async Task Repair_reports_a_plan_line_change()
    {
        project.Change("a", "CREATE A", "DROP A").Change("b", "CREATE B", "DROP B");
        await Engine().DeployAsync(new DeployOptions());
        project.WritePlan("a\nb !notx\n");

        var result = await Engine().RepairAsync(new RepairOptions { All = true });

        Assert.Equal(["plan line"], result.Repaired.Single().Scripts);
        Assert.True((await Engine().StatusAsync()).Certified);
        Assert.Equal(2, db.Changes.Single(c => c.Name == "b").Flags);
    }

    [Fact]
    public async Task Deploy_after_a_change_revert_runs_unchanged_repeatables_again()
    {
        project.Change("a", "CREATE A", "DROP A").Repeatable("procs/p.sql", "PRINT p1");
        await Engine().DeployAsync(new DeployOptions());
        project.Repeatable("procs/p.sql", "PRINT p2");
        await Engine().DeployAsync(new DeployOptions());

        await Engine().RevertAsync(new RevertOptions { Last = 1, DryRun = true });
        Assert.Empty((await Engine().DeployAsync(new DeployOptions())).Repeatables);

        await Engine().RevertAsync(new RevertOptions { Last = 1 });
        Assert.Equal(["procs/p.sql"], (await Engine().DeployAsync(new DeployOptions { DryRun = true })).Repeatables);
        Assert.Empty((await Engine().DeployAsync(new DeployOptions { SkipRepeatables = true })).Repeatables);

        var ran = db.Executed.Count;
        var result = await Engine().DeployAsync(new DeployOptions());

        Assert.Equal(["procs/p.sql"], result.Repeatables);
        Assert.Equal("PRINT p2", db.Executed[^1]);
        Assert.Equal(ran + 1, db.Executed.Count);
        var row = db.Repeatables.Single();
        Assert.Equal("PRINT p2", row.Script);
        Assert.Equal("PRINT p1", row.PreviousScript);
        Assert.Empty((await Engine().DeployAsync(new DeployOptions())).Repeatables);
    }

    [Fact]
    public async Task A_failed_reapply_is_tried_again_on_the_next_deploy()
    {
        project.Change("a", "CREATE A", "DROP A").Repeatable("procs/ok.sql", "PRINT ok").Repeatable("procs/p.sql", "PRINT p");
        await Engine().DeployAsync(new DeployOptions());
        await Engine().RevertAsync(new RevertOptions { Last = 1 });

        project.Repeatable("procs/p.sql", "FAIL");
        await Assert.ThrowsAnyAsync<Exception>(() => Engine().DeployAsync(new DeployOptions()));
        project.Repeatable("procs/p.sql", "PRINT p");

        Assert.Equal(["procs/ok.sql", "procs/p.sql"], (await Engine().DeployAsync(new DeployOptions())).Repeatables);
        Assert.Empty((await Engine().DeployAsync(new DeployOptions())).Repeatables);
    }

    [Fact]
    public async Task Reapply_repeatables_runs_them_all_once_and_a_repeatable_revert_does_not_ask_for_it()
    {
        project.Change("a", "CREATE A", "DROP A").Repeatable("views/v.sql", "PRINT v1").Repeatable("views/w.sql", "PRINT w");
        await Engine().DeployAsync(new DeployOptions());

        Assert.Equal(["views/v.sql", "views/w.sql"], (await Engine().DeployAsync(new DeployOptions { ReapplyRepeatables = true })).Repeatables);
        Assert.Null(db.Repeatables.Single(r => r.Name == "views/w.sql").PreviousScript);
        Assert.Empty((await Engine().DeployAsync(new DeployOptions())).Repeatables);

        project.Repeatable("views/v.sql", "PRINT v2");
        await Engine().DeployAsync(new DeployOptions());
        await Engine().RevertAsync(new RevertOptions { Repeatables = ["views/v.sql"] });
        Assert.Equal(["views/v.sql"], (await Engine().DeployAsync(new DeployOptions())).Repeatables);
    }

    [Fact]
    public async Task Repeatable_revert_reapplies_the_previous_definition()
    {
        project.Change("a", "CREATE A", "DROP A").Repeatable("views/v.sql", "PRINT v1");
        await Engine().DeployAsync(new DeployOptions());
        var once = await Assert.ThrowsAsync<MigrationException>(() => Engine().RevertAsync(new RevertOptions { Repeatables = ["views/v.sql"] }));
        Assert.Contains("only been applied once", once.Message, StringComparison.Ordinal);

        project.Repeatable("views/v.sql", "PRINT v2");
        await Engine().DeployAsync(new DeployOptions());

        var dry = await Engine().RevertAsync(new RevertOptions { Repeatables = ["views/v.sql"], DryRun = true });
        Assert.Equal(["views/v.sql"], dry.Repeatables);
        Assert.Equal("PRINT v2", db.Repeatables.Single().Script);

        var result = await Engine().RevertAsync(new RevertOptions { Repeatables = ["views/v.sql"] });

        Assert.Equal(["views/v.sql"], result.Repeatables);
        Assert.Empty(result.Reverted);
        Assert.Equal("PRINT v1", db.Executed[^1]);
        var row = db.Repeatables.Single();
        Assert.Equal("PRINT v1", row.Script);
        Assert.Equal("PRINT v2", row.PreviousScript);
        Assert.Single(db.Objects);
        Assert.Equal(["views/v.sql"], (await Engine().DeployAsync(new DeployOptions())).Repeatables);
        Assert.Equal("PRINT v2", db.Repeatables.Single().Script);
    }

    [Fact]
    public async Task Revert_needs_exactly_one_selector()
    {
        project.Change("a", "CREATE A", "DROP A");
        await Assert.ThrowsAsync<MigrationException>(() => Engine().RevertAsync(new RevertOptions { All = true, Repeatables = ["views/v.sql"] }));
        await Assert.ThrowsAsync<MigrationException>(() => Engine().RevertAsync(new RevertOptions { Repeatables = ["views/missing.sql"] }));
    }

    [Fact]
    public async Task Drift_against_a_snapshot_in_an_older_fingerprint_format_is_a_warning_until_the_next_deploy()
    {
        project.Change("a", "CREATE A", "DROP A");
        await Engine().DeployAsync(new DeployOptions());
        db.Meta.Remove(MigrationEngine.SchemaFormatMetaKey);
        db.Objects.Add("FORMAT_CHANGE");

        var upgraded = new FakeProvider { FormatVersion = 2 };
        var result = await Engine(p: upgraded).VerifyAsync();
        Assert.True(result.Drifted);
        Assert.True(result.Ok);
        Assert.True(await Engine(p: upgraded).RecordedWithOtherSchemaFormatAsync());

        project.Change("b", "CREATE B", "DROP B");
        await Engine(p: upgraded).DeployAsync(new DeployOptions());
        Assert.Equal("2", db.Meta[MigrationEngine.SchemaFormatMetaKey]);
        db.Objects.Add("REAL_DRIFT");
        Assert.False((await Engine(p: upgraded).VerifyAsync()).Ok);
    }
}
