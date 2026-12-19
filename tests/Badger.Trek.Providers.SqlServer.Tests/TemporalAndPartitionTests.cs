using System.Text.Json.Nodes;
using Badger.Trek.Core.Configuration;
using Badger.Trek.Core.Engine;
using Badger.Trek.Core.Project;
using Badger.Trek.Core.Providers;
using Microsoft.Data.SqlClient;

namespace Badger.Trek.Providers.SqlServer.Tests;

[Collection("sqlserver")]
public sealed class TemporalAndPartitionTests(SqlServerFixture fixture)
{
    private const string DeployTemplate = """
        CREATE PARTITION FUNCTION pfSaleDate (date) AS RANGE RIGHT FOR VALUES ('2026-01-01', '2026-02-01');
        CREATE PARTITION SCHEME psSaleDate AS PARTITION pfSaleDate ALL TO ([PRIMARY]);
        CREATE TABLE dbo.Sale (
            SaleDate date NOT NULL,
            Id int NOT NULL,
            Amount money NOT NULL,
            CONSTRAINT PK_Sale PRIMARY KEY (SaleDate, Id)) ON psSaleDate (SaleDate);
        CREATE INDEX IX_Sale_Id ON dbo.Sale (Id) ON psSaleDate (SaleDate);

        -- history table named by SQL Server: MSSQL_TemporalHistoryFor_<object id>, different on every server
        CREATE TABLE dbo.Price (
            Id int NOT NULL CONSTRAINT PK_Price PRIMARY KEY,
            Amount money NOT NULL,
            ValidFrom datetime2 GENERATED ALWAYS AS ROW START HIDDEN NOT NULL,
            ValidTo datetime2 GENERATED ALWAYS AS ROW END HIDDEN NOT NULL,
            PERIOD FOR SYSTEM_TIME (ValidFrom, ValidTo))
        WITH (SYSTEM_VERSIONING = ON);

        CREATE TABLE dbo.Rate (
            Id int NOT NULL CONSTRAINT PK_Rate PRIMARY KEY,
            ValidFrom datetime2 GENERATED ALWAYS AS ROW START NOT NULL,
            ValidTo datetime2 GENERATED ALWAYS AS ROW END NOT NULL,
            PERIOD FOR SYSTEM_TIME (ValidFrom, ValidTo))
        WITH (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.RateHistory{retention}));
        """;

    private const string Revert = """
        DECLARE @history nvarchar(300) = (
            SELECT QUOTENAME(SCHEMA_NAME(h.schema_id)) + N'.' + QUOTENAME(h.name)
            FROM sys.tables t JOIN sys.tables h ON h.object_id = t.history_table_id
            WHERE t.object_id = OBJECT_ID(N'dbo.Price'));
        ALTER TABLE dbo.Price SET (SYSTEM_VERSIONING = OFF);
        DROP TABLE dbo.Price;
        EXEC (N'DROP TABLE ' + @history);

        ALTER TABLE dbo.Rate SET (SYSTEM_VERSIONING = OFF);
        DROP TABLE dbo.Rate, dbo.RateHistory;

        DROP TABLE dbo.Sale;
        DROP PARTITION SCHEME psSaleDate;
        DROP PARTITION FUNCTION pfSaleDate;
        """;

    private readonly SqlServerProvider provider = new();

    // SQL Server 2016 has no HISTORY_RETENTION_PERIOD: history is kept forever, fingerprinted as -1 / INFINITE.
    private string Deploy => DeployTemplate.Replace("{retention}", fixture.SupportsHistoryRetention ? ", HISTORY_RETENTION_PERIOD = 6 MONTHS" : string.Empty, StringComparison.Ordinal);

    private string RateRetention => fixture.SupportsHistoryRetention ? "6|MONTH" : "-1|INFINITE";

    [SkippableFact]
    public async Task Temporal_and_partitioned_schemas_fingerprint_the_same_on_every_database_and_round_trip()
    {
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        using var project = new ProjectDir();
        project.Change("sales-and-prices", Deploy, Revert);
        await using var a = await DatabaseAsync();
        await using var b = await DatabaseAsync();

        string dump;
        await using (var e = await EngineAsync(a.Environment(), project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
            dump = (await e.Engine.GetRecordedSchemaAsync())!.Dump;
        }

        Assert.Contains("temporal|dbo.Price|SYSTEM_VERSIONED_TEMPORAL_TABLE|ValidFrom|ValidTo|dbo.MSSQL_TemporalHistoryFor_<dbo.Price>|-1|INFINITE", dump, StringComparison.Ordinal);
        Assert.Contains($"temporal|dbo.Rate|SYSTEM_VERSIONED_TEMPORAL_TABLE|ValidFrom|ValidTo|dbo.RateHistory|{RateRetention}", dump, StringComparison.Ordinal);
        Assert.Contains("|AS_ROW_START|hidden", dump, StringComparison.Ordinal);
        Assert.Contains("pfunction|pfSaleDate|date|3|10|0||RIGHT|2026-01-01,2026-02-01", dump, StringComparison.Ordinal);
        Assert.Contains("pscheme|psSaleDate|pfSaleDate|PRIMARY,PRIMARY,PRIMARY,PRIMARY\n", dump, StringComparison.Ordinal);
        Assert.Contains("partitioned|dbo.Sale|PK_Sale|psSaleDate|SaleDate", dump, StringComparison.Ordinal);
        Assert.Contains("partitioned|dbo.Sale|IX_Sale_Id|psSaleDate|SaleDate", dump, StringComparison.Ordinal);
        Assert.DoesNotContain("TemporalHistoryFor_1", dump, StringComparison.Ordinal);
        Assert.DoesNotContain("TemporalHistoryFor_9", dump, StringComparison.Ordinal);

        // A second database gets different object ids, so a different anonymous history table name, but the same fingerprint.
        await using (var e = await EngineAsync(b.Environment(), project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
            Assert.Equal(dump, (await e.Engine.GetRecordedSchemaAsync())!.Dump);
            Assert.True((await e.Engine.VerifyAsync()).Ok);

            Assert.Equal(["sales-and-prices"], (await e.Engine.RevertAsync(new RevertOptions { All = true })).Reverted);
            Assert.DoesNotContain("temporal|", await e.Engine.CaptureSchemaAsync(), StringComparison.Ordinal);
            await e.Engine.DeployAsync(new DeployOptions());
            Assert.Equal(dump, await e.Engine.CaptureSchemaAsync());
        }
    }

    [SkippableFact]
    public async Task Servers_without_history_retention_columns_fingerprint_temporal_tables_as_infinite_retention()
    {
        // SQL Server 2016 has no sys.tables.history_retention_period(_unit_desc): queries naming them fail to compile.
        // Force that path on this server and check the fingerprint and the scripting model still work.
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        using var project = new ProjectDir();
        project.Change("sales-and-prices", Deploy, Revert);
        await using var db = await DatabaseAsync();
        await using var e = await EngineAsync(db.Environment(), project);
        await e.Engine.DeployAsync(new DeployOptions());
        var current = await e.Engine.CaptureSchemaAsync();

        ((SqlServerSession)e.Session).HasHistoryRetention = false;
        var old = await e.Engine.CaptureSchemaAsync();
        Assert.Equal(current.Replace("dbo.RateHistory|6|MONTH", "dbo.RateHistory|-1|INFINITE", StringComparison.Ordinal), old);
        Assert.Contains("temporal|dbo.Price|SYSTEM_VERSIONED_TEMPORAL_TABLE|ValidFrom|ValidTo|dbo.MSSQL_TemporalHistoryFor_<dbo.Price>|-1|INFINITE", old, StringComparison.Ordinal);

        var schema = await provider.Exporter.ExportAsync(e.Session, new Core.Conversion.ExportOptions { StateSchema = "trek" }, CancellationToken.None);
        Assert.Contains(schema.Tables, t => t.Name.Name == "Rate");
    }

    [SkippableFact]
    public async Task Servers_without_graph_tables_still_list_the_columns_to_copy()
    {
        // sys.columns.graph_type arrived in SQL Server 2017; 'trek convert data' failed on 2016 with "Invalid column name".
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        using var project = new ProjectDir();
        project.Change("sales-and-prices", Deploy, Revert);
        await using var db = await DatabaseAsync();
        await using var e = await EngineAsync(db.Environment(), project);
        await e.Engine.DeployAsync(new DeployOptions());
        var price = new Core.Conversion.PortableName("dbo", "Price");
        var current = await provider.Data!.ColumnsAsync(e.Session, price, CancellationToken.None);

        ((SqlServerSession)e.Session).HasGraphTables = false;
        var old = await provider.Data.ColumnsAsync(e.Session, price, CancellationToken.None);
        Assert.Equal(["Id", "Amount", "ValidFrom", "ValidTo"], old.Select(c => c.Name));
        Assert.Equal(current, old);
    }

    [SkippableFact]
    public async Task Partition_boundaries_are_drift_unless_the_environment_ignores_them()
    {
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        using var project = new ProjectDir();
        project.Change("sales-and-prices", Deploy, Revert);
        await using var strict = await DatabaseAsync();
        await using var window = await DatabaseAsync();
        const string slide = "ALTER PARTITION SCHEME psSaleDate NEXT USED [PRIMARY]; ALTER PARTITION FUNCTION pfSaleDate() SPLIT RANGE ('2026-03-01');";

        await using (var e = await EngineAsync(strict.Environment(), project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
            await e.Session.ExecuteAsync(slide, null, CancellationToken.None);
            Assert.False((await e.Engine.VerifyAsync()).Ok);

            var recorded = (await e.Engine.GetRecordedSchemaAsync())!.Dump;
            var diff = SchemaDiff.Compare(provider.Schema.Parse(recorded), provider.Schema.Parse(await e.Engine.CaptureSchemaAsync()));
            var changed = Assert.Single(diff);
            Assert.Equal((SchemaDifferenceKind.Changed, "pfunction pfSaleDate"), (changed.Kind, changed.Key));
            Assert.EndsWith("|2026-01-01,2026-02-01,2026-03-01", changed.Right, StringComparison.Ordinal);
        }

        await using (var e = await EngineAsync(window.Environment(ignoreBoundaries: true), project))
        {
            await e.Engine.DeployAsync(new DeployOptions());
            var dump = (await e.Engine.GetRecordedSchemaAsync())!.Dump;
            Assert.Contains("pfunction|pfSaleDate|date|3|10|0||RIGHT\n", dump + "\n", StringComparison.Ordinal);
            Assert.Contains("pscheme|psSaleDate|pfSaleDate|PRIMARY\n", dump + "\n", StringComparison.Ordinal);

            await e.Session.ExecuteAsync(slide, null, CancellationToken.None);
            Assert.True((await e.Engine.VerifyAsync()).Ok);
        }
    }

    [SkippableFact]
    public async Task Whitespace_around_a_module_definition_does_not_change_the_fingerprint()
    {
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        await using var a = await DatabaseAsync();
        await using var b = await DatabaseAsync();
        var dumps = new List<string>();
        foreach (var (db, sql) in new[] { (a, "\n  CREATE VIEW dbo.v AS SELECT 1 AS x;\r\n\r\n"), (b, "CREATE VIEW dbo.v AS SELECT 1 AS x;") })
        {
            await using var session = await provider.OpenSessionAsync(db.Environment(), SessionContext.Empty, CancellationToken.None);
            await session.ExecuteAsync(sql, null, CancellationToken.None);
            dumps.Add(await provider.Schema.CaptureAsync(session, "trek", CancellationToken.None));
        }

        Assert.Equal(dumps[0], dumps[1]);
        Assert.Contains("module|V |dbo.v|CREATE VIEW dbo.v AS SELECT 1 AS x;", dumps[0], StringComparison.Ordinal);
    }

    [SkippableFact]
    public async Task Two_projects_in_one_database_each_fingerprint_only_their_own_schema()
    {
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        await using var db = await DatabaseAsync();
        await using var session = await provider.OpenSessionAsync(db.Environment(), SessionContext.Empty, CancellationToken.None);
        foreach (var app in new[] { "billing", "sales" })
        {
            foreach (var sql in new[]
            {
                $"CREATE SCHEMA {app};",
                $"CREATE SCHEMA trek_{app};",
                $"CREATE TABLE trek_{app}.changes (id int NOT NULL PRIMARY KEY);",
                $"CREATE TABLE {app}.Doc (id int NOT NULL PRIMARY KEY, total decimal(9,2) NOT NULL DEFAULT 0, CONSTRAINT CK_{app}_total CHECK (total >= 0));",
                $"CREATE INDEX IX_Doc_total ON {app}.Doc (total);",
                $"CREATE VIEW {app}.vDoc AS SELECT id FROM {app}.Doc;",
                $"CREATE PROCEDURE {app}.GetDoc AS SELECT id FROM {app}.Doc;",
                $"CREATE SEQUENCE {app}.DocNo AS int START WITH 1;",
                $"CREATE TYPE {app}.Money2 FROM decimal(9,2);",
            })
            {
                await session.ExecuteAsync(sql, null, CancellationToken.None);
            }
        }

        var billing = new SchemaScope(["billing"], []);
        var before = billing.Filter(provider.Schema, await provider.Schema.CaptureAsync(session, "trek_billing", CancellationToken.None));
        Assert.Contains("schema|billing", before, StringComparison.Ordinal);
        Assert.Contains("module|P |billing.GetDoc|", before, StringComparison.Ordinal);
        Assert.Contains("column|billing.Doc|", before, StringComparison.Ordinal);
        Assert.DoesNotContain("sales", before, StringComparison.Ordinal);

        // The other project changes its schema and its journal: this project's fingerprint does not move.
        await session.ExecuteAsync("ALTER TABLE sales.Doc ADD note nvarchar(50) NULL;", null, CancellationToken.None);
        await session.ExecuteAsync("CREATE TABLE trek_sales.events (id int NOT NULL);", null, CancellationToken.None);
        Assert.Equal(before, billing.Filter(provider.Schema, await provider.Schema.CaptureAsync(session, "trek_billing", CancellationToken.None)));

        await session.ExecuteAsync("ALTER TABLE billing.Doc ADD note nvarchar(50) NULL;", null, CancellationToken.None);
        Assert.NotEqual(before, billing.Filter(provider.Schema, await provider.Schema.CaptureAsync(session, "trek_billing", CancellationToken.None)));
    }

    [SkippableFact]
    public async Task Two_projects_that_share_a_schema_each_verify_only_their_own_tables()
    {
        Skip.If(fixture.MasterConnectionString is null, fixture.UnavailableReason);
        await using var db = await DatabaseAsync();
        await using (var setup = await provider.OpenSessionAsync(db.Environment(), SessionContext.Empty, CancellationToken.None))
        {
            await setup.ExecuteAsync("CREATE SCHEMA app;", null, CancellationToken.None);
        }

        // Both projects work in schema app: orders owns Order*, stock owns Stock* and one procedure.
        var ordersEnv = db.Environment() with { StateSchema = "trek_orders", Scope = new SchemaScope(["app.Order*"], []) };
        var stockEnv = db.Environment() with { StateSchema = "trek_stock", Scope = new SchemaScope(["app.Stock*", "app.GetStock"], []) };
        using var orders = new ProjectDir();
        using var stock = new ProjectDir();
        orders.Change("order", "CREATE TABLE app.[Order] (Id int NOT NULL CONSTRAINT PK_Order PRIMARY KEY);\nCREATE TABLE app.OrderLine (Id int NOT NULL, OrderId int NOT NULL CONSTRAINT FK_OrderLine_Order REFERENCES app.[Order] (Id));", "DROP TABLE app.OrderLine;\nDROP TABLE app.[Order];");
        stock.Change("stock", "CREATE TABLE app.Stock (Id int NOT NULL CONSTRAINT PK_Stock PRIMARY KEY, Qty int NOT NULL);\nGO\nCREATE PROCEDURE app.GetStock AS SELECT Id, Qty FROM app.Stock;", "DROP PROCEDURE app.GetStock;\nDROP TABLE app.Stock;");

        await using (var o = await EngineAsync(ordersEnv, orders))
        {
            await o.Engine.DeployAsync(new DeployOptions());
        }

        await using (var s = await EngineAsync(stockEnv, stock))
        {
            await s.Engine.DeployAsync(new DeployOptions());
            var dump = await s.Engine.CaptureSchemaAsync();
            Assert.Contains("column|app.Stock|", dump, StringComparison.Ordinal);
            Assert.Contains("module|P |app.GetStock|", dump, StringComparison.Ordinal);
            Assert.DoesNotContain("Order", dump, StringComparison.Ordinal);
            Assert.DoesNotContain("trek_", dump, StringComparison.Ordinal);
        }

        // Each project deployed after the other one changed the schema they share: neither sees drift.
        await using (var o = await EngineAsync(ordersEnv, orders))
        {
            var result = await o.Engine.VerifyAsync();
            Assert.False(result.Drifted);
            Assert.True(result.Ok, string.Join("; ", result.Problems));
        }

        // stock deploys another change: still no drift for orders.
        stock.Change("stock-location", "ALTER TABLE app.Stock ADD Location nvarchar(20) NULL;\nCREATE TABLE app.StockMove (Id int NOT NULL);", "DROP TABLE app.StockMove;\nALTER TABLE app.Stock DROP COLUMN Location;");
        await using (var s = await EngineAsync(stockEnv, stock))
        {
            await s.Engine.DeployAsync(new DeployOptions());
            Assert.True((await s.Engine.VerifyAsync()).Ok);
        }

        await using (var o = await EngineAsync(ordersEnv, orders))
        {
            Assert.True((await o.Engine.VerifyAsync()).Ok);

            // A change outside trek to an orders table is drift for orders only.
            await o.Session.ExecuteAsync("ALTER TABLE app.OrderLine ADD Hotfix int NULL;", null, CancellationToken.None);
            var result = await o.Engine.VerifyAsync();
            Assert.True(result.Drifted);
            Assert.False(result.Ok);
        }

        await using (var s = await EngineAsync(stockEnv, stock))
        {
            Assert.True((await s.Engine.VerifyAsync()).Ok);
        }
    }

    [Fact]
    public void Fingerprint_settings_are_validated()
    {
        var bad = new DeploymentEnvironment { Name = "p", Host = "x", Authentication = AuthenticationKind.Integrated, ProviderSettings = (JsonObject)JsonNode.Parse("""{ "schemaFingerprint": { "partitionBoundaries": "sometimes" } }""")! };
        Assert.Contains(provider.ValidateEnvironment(bad), p => p.Contains("invalid schemaFingerprint settings", StringComparison.Ordinal));

        var good = bad with { ProviderSettings = (JsonObject)JsonNode.Parse("""{ "schemaFingerprint": { "partitionBoundaries": "ignore" } }""")! };
        Assert.Empty(provider.ValidateEnvironment(good));
        Assert.Equal(PartitionBoundaries.Ignore, SchemaFingerprintSettings.From(good).PartitionBoundaries);
    }

    private async Task<TestDatabase> DatabaseAsync()
    {
        var name = "trek_tp_" + Guid.NewGuid().ToString("N")[..12];
        await using var master = new SqlConnection(fixture.MasterConnectionString);
        await master.OpenAsync();
        await using var create = new SqlCommand($"CREATE DATABASE [{name}];", master);
        await create.ExecuteNonQueryAsync();
        return new TestDatabase(fixture.MasterConnectionString!, name);
    }

    private async Task<EngineHandle> EngineAsync(DeploymentEnvironment environment, ProjectDir project)
    {
        var session = await provider.OpenSessionAsync(environment, SessionContext.Empty, CancellationToken.None);
        var engine = new MigrationEngine(MigrationProject.Load(project.Root, provider.Id), provider, environment, session, new Actor("tests", "host", "0.0.0"));
        return new EngineHandle(engine, session);
    }

    private sealed record EngineHandle(MigrationEngine Engine, IDatabaseSession Session) : IAsyncDisposable
    {
        public ValueTask DisposeAsync() => Session.DisposeAsync();
    }

    private sealed class TestDatabase(string master, string name) : IAsyncDisposable
    {
        public DeploymentEnvironment Environment(bool ignoreBoundaries = false) => new()
        {
            Name = "test",
            ConnectionString = new SqlConnectionStringBuilder(master) { InitialCatalog = name }.ConnectionString,
            ProviderSettings = ignoreBoundaries ? (JsonObject)JsonNode.Parse("""{ "schemaFingerprint": { "partitionBoundaries": "ignore" } }""")! : [],
        };

        public async ValueTask DisposeAsync()
        {
            SqlConnection.ClearAllPools();
            await using var connection = new SqlConnection(master);
            await connection.OpenAsync();
            await using var drop = new SqlCommand($"ALTER DATABASE [{name}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [{name}];", connection);
            await drop.ExecuteNonQueryAsync();
        }
    }

    private sealed class ProjectDir : IDisposable
    {
        public string Root { get; } = Path.Combine(Path.GetTempPath(), "trek-tp", Guid.NewGuid().ToString("N"));

        public ProjectDir()
        {
            Directory.CreateDirectory(Path.Combine(Root, MigrationProject.ChangesFolder));
            File.WriteAllText(Path.Combine(Root, "trek.plan"), string.Empty);
        }

        public void Change(string name, string deploy, string revert)
        {
            var dir = Path.Combine(Root, MigrationProject.ChangesFolder, name);
            Directory.CreateDirectory(dir);
            File.WriteAllText(Path.Combine(dir, MigrationProject.DeployFile), deploy);
            File.WriteAllText(Path.Combine(dir, MigrationProject.RevertFile), revert);
            File.AppendAllText(Path.Combine(Root, "trek.plan"), name + "\n");
        }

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
