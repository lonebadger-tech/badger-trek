# Changelog

All notable changes to Badger Trek. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/). The website's [version history](https://lonebadger.tech/badger-trek/releases/) has the full release notes.

## 0.9.1 (December 2026)

### Fixed

- Generated changes (`trek add --from-diff`, `trek diff-schema --script`) now apply `scope` to schemas and to objects that belong to no schema. Before, they could script another project's `CREATE SCHEMA`, sequences, types and synonyms, partition functions and schemes (SQL Server), or extensions, casts, event triggers, foreign servers, publications and default privileges (PostgreSQL). A partition scheme or function outside the scope is still scripted when a table in scope uses it.
- `trek diff-schema` warns when the recorded schema was captured under a different `scope`, instead of listing everything that moved out of scope as removed.

## 0.9.0 (December 2026)

### Added

- `scope:` limits a project to the part of a database it owns, for databases that several projects share. It takes `include` and `exclude` lists of name patterns (`billing`, `dbo.Billing_*`, `app.Order*`), at the top of `trek.yaml` for every environment or on one environment. The schema fingerprint (`trek verify`, `trek diff-schema`) and generated changes (`trek add --from-diff`, `diff-schema --script`) then see only what is in scope, so another project's deploy is no longer reported as drift. It works on every database, by schema, by table prefix or object by object, including projects that share a schema.
- A deploy records the fingerprint again when the scope has changed since it was recorded, even with nothing to deploy; until then `trek verify` warns instead of reporting drift.

### Changed

- Provider authors: `SchemaEntry` has a `Name` (the object's name without its kind) that scope patterns match; by default it is the key after its first space. `SchemaScriptOptions` has a `Scope`.

## 0.8.2 (December 2026)

### Fixed

- The first deploy after `trek revert` of a change runs every repeatable again, changed or not. A revert script can drop an object a repeatable owns (a procedure, a view over a dropped table); the repeatable's hash was unchanged, so the next deploy skipped it and the object stayed missing. The revert sets `reapply_repeatables` in the journal's meta table and the deploy clears it once every repeatable has run. Scripts no longer need to delete rows from trek's `repeatables` table to get this.

### Added

- `trek deploy --reapply-repeatables` runs every repeatable again on request, for objects dropped outside trek or a restored backup. Re-running an unchanged repeatable keeps its stored previous definition for `trek revert --repeatable`.

## 0.8.1 (December 2026)

### Security

- Built with .NET 10.0.16 (SDK 10.0.405), Microsoft's December 2026 security update; `global.json` pins the SDK and CI and the release workflow use it. The standalone downloads include that runtime; the .NET tool and the portable build use the installed .NET 10 runtime, which should be 10.0.16 or later.
- Dependencies updated to their latest patch releases: Microsoft.Data.SqlClient 7.1.2, Npgsql 10.0.4, Microsoft.Data.Sqlite 10.0.16, System.Security.Cryptography.Pkcs 10.0.16, SSH.NET 2026.0.1, System.CommandLine 2.0.16, YamlDotNet 18.1.1.

## 0.8.0 (November 2026)

### Added

- `trek convert` translates Oracle functions, procedures and triggers to PL/pgSQL and PostgreSQL's to PL/SQL, statement by statement, instead of writing them commented out; T-SQL reaches PL/SQL and PL/SQL reaches T-SQL by way of PL/pgSQL. Declarations (`%TYPE`, `%ROWTYPE`, cursors), `IF`, `CASE`, loops, exception handlers and `COMMIT` carry over; `SELECT INTO` keeps Oracle's behaviour with no row (`INTO STRICT`, or a `NO_DATA_FOUND` handler the other way), `RAISE_APPLICATION_ERROR(-20001, ...)` becomes SQLSTATE `TK001` and back, `SQL%ROWCOUNT` / `FOUND`, `DBMS_OUTPUT.PUT_LINE` / `RAISE NOTICE` and `p();` / `CALL p()` map to each other, and a trigger becomes a trigger function and `CREATE TRIGGER` (or one Oracle trigger; statement triggers over transition tables, and SQL Server's triggers, become row triggers). Packages, pipelined and set-returning functions, compound triggers, `BULK COLLECT` and `FORALL` are still written commented out for review.

### Changed

- Oracle: a procedure, function, package, trigger or type that does not compile fails the statement (and the deploy) with the compiler's errors from `ALL_ERRORS`. Oracle creates such objects INVALID and reports success, so deploys used to continue with them.

## 0.7.1 (November 2026)

### Added

- Oracle: `trek import dbup --provider oracle` and `trek import grate --provider oracle` make Oracle projects, and `trek baseline --from dbup|grate` adopts Oracle databases those tools manage: DbUp's `SCHEMAVERSIONS` and grate's `GRATE_SCRIPTSRUN` (grate prefixes its tables with the schema name on Oracle) in the environment's schema, or `--journal`. grate's hashes are checked as on the other databases. `add --from-diff`, `diff-schema --script` and `convert schema` leave grate's Oracle tables out. RoundhousE on Oracle needs `--journal`.

## 0.7.0 (November 2026)

### Added

- **Oracle**: `trek init --provider oracle`, for Oracle Database 19c and 26ai, the long-term releases in Oracle's Premier Support (26ai tested on every build with Oracle Database Free; 19c through `oracle.minVersion`). Deploy, revert, verify, repeatables, bundles, the schema fingerprint and `diff-schema` work as on the other databases. trek deploys to the login's schema or to `schema`, and keeps its journal there as `TREK_*` tables; the deploy lock is a row held by a second connection. Oracle commits DDL as it runs, so changes run without a transaction. Scripts follow SQL*Plus: `;` ends a statement, a line holding `/` ends a PL/SQL block, SQL*Plus settings (`PROMPT`, `SET` ...) are skipped and `EXEC` works. Lint: SQL*Plus commands trek cannot run and a missing `/` (TREK005), `ALTER SESSION SET CURRENT_SCHEMA` (TREK009), and 26ai-only SQL while `oracle.minVersion` is 19 (TREK008). Connections by host and service, EZConnect, TNS alias or descriptor, TCPS with a wallet, and SSH tunnels; sign-in by password.
- Oracle: `trek add --from-diff` and `diff-schema --script` write Oracle changes. The shadow is a temporary user on the same server (or `--shadow-env`). Tables change with `ALTER TABLE` (columns added, dropped, renamed and modified; constraints, indexes, comments), foreign keys are added after every table exists, sequences change with `ALTER SEQUENCE`, and views, synonyms and PL/SQL are created again with `CREATE OR REPLACE` and a `/` line.
- Oracle: `trek convert schema` and `trek convert data` move an Oracle schema to SQL Server, PostgreSQL, MySQL, MariaDB or SQLite, and any of them to Oracle. Names are upper-cased (`--names upper`, new), types mapped for 19c (booleans as `NUMBER(1)` with a check, JSON as a checked `CLOB`, unbounded text as `VARCHAR2(4000 CHAR)`), identities and sequences continue after the copied rows, and views and expressions are translated (`NVL`, `DECODE`, `ROWNUM`, `(+)` joins, `LISTAGG`, `FROM DUAL`, `OFFSET`/`FETCH` ...). PL/SQL and PL/pgSQL code is written commented out for now. Rows load in one transaction with foreign keys deferred and triggers disabled.
- Oracle: `trek import flyway --provider oracle`, `trek import sqitch` (engine `oracle`) and `trek import ef` (Oracle.EntityFrameworkCore scripts, statements ended by `/` lines) make Oracle projects, and `trek baseline --from flyway|sqitch|ef` adopts databases those tools manage, reading their journals in the environment's schema. Flyway's `jdbc:oracle:thin:` URLs (EZConnect, `tcps://`, SID, descriptors, TNS aliases with `TNS_ADMIN`) become environments. `add --from-diff` and `diff-schema --script` leave Sqitch's Oracle registry tables out for projects imported from Sqitch.
- `THIRD-PARTY-NOTICES.md` ships in the package and the downloads, with the terms of Oracle's ODP.NET driver, which the Oracle provider redistributes.

### Fixed

- `trek init` writes `trek.yaml` (and the other files it creates) with a final newline, so text appended later starts on its own line.

## 0.6.0 (November 2026)

### Added

- **MySQL**: `trek init --provider mysql`, for MySQL 8.4 and 9.7, the LTS releases that are still supported (each tested on every build). Deploy, revert, verify, repeatables, bundles, the schema fingerprint and `diff-schema` work as on the other databases. MySQL commits DDL as it runs, so changes run without a transaction: a change that fails part-way keeps what already ran, and is recorded only when all of it has run. Scripts are split as the `mysql` client does, with `DELIMITER` around stored program bodies. The journal is `trek_*` tables in the environment's database, and the deploy lock is a named lock. `trek doctor` flags older MySQL releases, Innovation releases and MariaDB. Lint: `USE` (TREK009), mysql client commands and a stored program body without a delimiter (TREK005). Imports from other tools come later.
- MySQL: `trek add --from-diff` and `diff-schema --script` write MySQL changes. Tables change with `ALTER TABLE` (columns added in position, dropped, modified, moved and renamed; indexes, checks, options; a new character set with `CONVERT TO`), foreign keys are added after every table exists, and views, routines, triggers and events are created again without `DEFINER` and with a `DELIMITER` where needed. The shadow database is created on the same server.
- MySQL: `trek convert schema` and `trek convert data` move a MySQL database to SQL Server, PostgreSQL or SQLite, and any of them to MySQL. Types are mapped (`TINYINT(1)` and booleans, `ENUM` and `SET`, unsigned integers, `JSON`, `AUTO_INCREMENT` and identities), tables are InnoDB with `utf8mb4` and a case-sensitive or case-insensitive collation to match the source, and views are translated (MySQL and SQL Server or SQLite go by way of PostgreSQL's syntax). Functions, procedures and triggers are written commented out for now, with a REVIEW marker. Rows load into MySQL with multi-row inserts in one transaction, foreign keys checked before the commit.
- **MariaDB**: `trek init --provider mariadb`, for MariaDB 10.11, 11.4, 11.8 and 12.3, the LTS releases that are still supported (each tested on every build). It is the MySQL provider in MariaDB mode, so deploy, revert, verify, repeatables, bundles, the fingerprint (which also covers sequences), `diff-schema`, `add --from-diff` and the `DELIMITER` handling work as on MySQL. `trek convert` moves MariaDB to and from SQL Server, PostgreSQL, MySQL and SQLite: MariaDB's `UUID`, `INET6`, JSON (stored as `LONGTEXT` with a `json_valid` check) and sequences are mapped, and tables use the `utf8mb4_uca1400` collations. A `mysql` environment that turns out to be MariaDB (or the other way round) stops with the provider to use. `trek doctor` flags MariaDB releases that are short-term or past their end of life.

### Changed

- `trek convert schema` always needs `--to`. It no longer picks a target when converting between SQL Server and PostgreSQL: every provider converts to every other, and none is the default.

### Fixed

- `trek convert schema` no longer creates the target's default schema (`dbo`, `public`) when a source schema maps to it, and no longer drops it on revert.
- A converted view that calls a routine which could not be translated is commented out with it, so the project deploys; before, creating the view failed.
- `trek convert data` into SQL Server moves sequences past the copied values with `sp_sequence_get_range` instead of `ALTER SEQUENCE ... RESTART WITH`, which rewrote the sequence's start value, so `trek verify` reported drift right after a conversion with sequences.

## 0.5.0 (November 2026)

### Changed

- **Supported database versions follow their vendors' support.** trek supports, and CI tests, only versions that are still supported:
  - **SQL Server 2019 or later** (was 2016 SP1). SQL Server 2016 and 2017 are past or near the end of Microsoft's support, and lack what trek and `trek convert` now rely on (`STRING_AGG`, temporal history retention, secure enclaves). Azure SQL is unaffected. CI tests 2019, 2022 and 2025.
  - **PostgreSQL 15 or later** (was 12). The PostgreSQL project supports each major version for five years; 12, 13 and 14 have reached their end of life. CI tests 15 to 18.
  - **SQLite 3.26 or later**, unchanged: it is what RHEL 8 ships, which is supported until 2029.
  - `trek doctor` flags a SQL Server or PostgreSQL server older than that.

### Added

- Entity Framework Core: `trek import ef` turns EF Core migrations into a trek project, one change per migration, with each migration's `Up()` as `deploy.sql` and `Down()` as `revert.sql`. Point it at the project holding the migrations and trek runs `dotnet ef migrations script` for both directions, or give it the scripts (`up.sql --down down.sql`). The provider comes from the SQL (SQL Server, PostgreSQL or SQLite). EF's transactions and `__EFMigrationsHistory` rows are left out, and SQLite table rebuilds are `!notx`. `trek baseline --from ef` adopts databases EF already migrated by reading their `__EFMigrationsHistory`. Tested with EF Core 10.

### Fixed

- `trek convert schema --to sqlite` writes SQL that SQLite 3.26 runs, the default `sqlite.minVersion`, so the converted project no longer fails its own lint (TREK008). PostgreSQL's `->`/`->>`/`#>>` become `json_extract` (a chain becomes one path), `NULLS FIRST`/`LAST` an `IS NULL` sort key, an aggregate's `FILTER (WHERE ...)` a `CASE` inside it, `RIGHT JOIN` a `LEFT JOIN` with the sides swapped, and `UPDATE ... FROM` in a trigger correlated subqueries. `RETURNING` in a trigger is left out, since SQLite does not allow it there, and an `UPDATE` or `DELETE` in a trigger no longer gives its target table an alias, which SQLite rejects in triggers (the table name is used instead). Generated columns, `FULL JOIN` and `ORDER BY` inside an aggregate, which have no older form, get a REVIEW marker naming the SQLite version they need.
- `trek convert data` into SQLite with a relative `database:` finds the file the converted project was deployed to, whether `trek deploy` ran in the target folder or with `-C` from the source folder. It stops when both candidate files exist, or neither, instead of loading into or creating the wrong file.

## 0.4.1 (November 2026)

### Fixed

- A database deployed by Badger SQL Migrate (0.3.0 and earlier) no longer looks empty: 0.4.0 found no journal in state schema `trek`, showed every change as pending, and `trek deploy` would have run them all again. Every command that reads or creates the journal now stops when only a Badger SQL Migrate journal (state schema `bsm`, `bsm_*` tables on SQLite) is there, and prints the provider's SQL to move it to `trek` once, keeping the history, or suggests `stateSchema: bsm`. trek still reads nothing from the old journal itself.
- With `bsm.yaml` and no `trek.yaml`, trek explains the rename instead of suggesting `trek init`.
- The nuget.org package page and `trek ai-guide` explain the rename. The new [Upgrading from Badger SQL Migrate](https://lonebadger.tech/badger-trek/docs/upgrading/) page replaces the 0.4.0 advice to adopt each database with `trek baseline`.

## 0.4.0 (November 2026)

**Breaking: renamed from Badger SQL Migrate to Badger Trek, with no backwards compatibility.** The command is `trek`, the NuGet package `Badger.Trek` (the `Badger.SqlMigrate` package is deprecated), and the repository `lonebadger-tech/badger-trek`. Everything the tool names follows: project files `trek.yaml` and `trek.plan`, the `trek` journal schema (`trek_*` tables on SQLite), `-- trek:` script directives, `{trek.*}` variables, `TREK_*` environment variables, `~/.trek`, and lint codes `TREK001` and up. trek does not read anything from 0.3.0 and earlier (`bsm.yaml`, the `bsm` journal, `BSM_*` variables): pointed at a database deployed by an earlier version, it finds no journal. To move over, uninstall `Badger.SqlMigrate`, install `Badger.Trek`, rename the project files and the names inside the scripts, and adopt each existing database with `trek baseline`.

### Added

- SQL projects (SSDT): `trek import sqlproj` converts classic and SDK-style `.sqlproj` projects into changes in dependency order (with generated reverts, repeatables for views and routines, the post-deployment script and SqlCmdVariables), and `trek baseline --from sqlproj` adopts databases published from the dacpac. Every `trek baseline` on SQL Server records the repeatables whose live definition already matches.
- AI assistants: `trek mcp` (a Model Context Protocol server that edits project files and never connects to a database), `trek ai-guide`, and an `AGENTS.md` written by `trek init` and `trek import` (`--no-agents-file` to skip). `--json` output for `add`, `rework`, `tag`, `init`, `render` and `plan check`.
- SQLite provider (`trek init --provider sqlite`): database files with the engine built in, nothing to install. Statement splitting as the `sqlite3` shell does it (trigger bodies included), lint for dot-commands and statements that cannot run in a transaction, journal tables prefixed `trek_`, a file lock held for the whole deploy, a schema fingerprint, and `add --from-diff` / `diff-schema --script` that use `ALTER TABLE` where SQLite can and the documented table rebuild where it cannot (with foreign keys switched off when other tables refer to the rebuilt one). Imports take `--provider sqlite`; Sqitch SQLite projects and Flyway `jdbc:sqlite:` URLs map to it.
- `trek convert schema` and `trek convert data`: move a live database between SQL Server, PostgreSQL and SQLite, in any direction (`--to` picks the target). The schema becomes a new trek project for the other provider (types mapped, names lowercased or snake_cased for PostgreSQL, views, functions, procedures and triggers translated, every uncertain spot marked `REVIEW trek convert` and listed in `CONVERSION.md`); the rows are then copied (bulk copy, `COPY`, or prepared inserts for SQLite) and row counts compared. To SQLite, schemas become table-name prefixes, routines are kept commented out (single-expression functions are inlined into views), and trigger logic is flattened into SQLite's statement-only triggers.
- `trek add --author`; the default author is `TREK_AUTHOR`, then git's `user.name`, then the OS user name.
- `env show` and `vars` show unset `${env:...}` references as written instead of failing.
- A missing SQL Server database now gives "Could not open database 'x': it does not exist ... create it first" instead of the login error, and connection descriptions show a port only when one is configured.
- `vars` and `render` no longer need the environment's password or other sign-in secrets.
- Documented checking whether a database is at the build's plan head, and fast test databases from a template.

### Changed

- **Behaviour change for SQLite projects.** SQLite 3.26 and later: `sqlite.minVersion` in `trek.yaml` (default `"3.26"`) is the oldest SQLite that opens the project's databases, often the operating system's (3.26 on RHEL 8, 3.34 on RHEL 9). `add --from-diff` and `diff-schema --script` use only SQL it understands, so below 3.35 a dropped column is a table rebuild instead of `ALTER TABLE ... DROP COLUMN` (raise `minVersion` to get it back). Lint warns (TREK008) about SQL newer than `minVersion`, such as `RETURNING`, `STRICT` tables, generated columns and `->>`. CI tests the SQLite provider against the SQLite of AlmaLinux 8 and 9, Ubuntu 22.04 and 24.04 and Debian 12.

### Fixed

- Fixed: SQLite projects failed on Linux systems older than glibc 2.33 (RHEL 8, Ubuntu 20.04, Debian 11) because the built-in SQLite could not load. trek now uses the system's libsqlite3 there (3.26 or later), `TREK_SQLITE_LIBRARY` picks a library explicitly, and `trek doctor` shows which engine is in use.
- Fixed: reading the schema of SQLite databases (for `diff-schema`, `add --from-diff`, `convert`) used `sqlite_schema` and `pragma_table_list`, which need SQLite 3.33 and 3.37.
- Fixed: deploy, verify and `add --from-diff` failed on SQL Server 2016 ("Invalid column name 'history_retention_period'"); temporal tables now fingerprint the same on 2016 and later.
- Fixed more SQL Server 2016 failures, found running the tests and an end-to-end project on SQL Server 2016 and 2025 LocalDB: scripts from `add --from-diff` that drop an unnamed unique key or foreign key used `STRING_AGG` (SQL Server 2017+); deploying with Always Encrypted keys failed with "Invalid column name 'allow_enclave_computations'"; and `trek convert data` failed with "Invalid column name 'graph_type'". A column master key with `enclaveComputations` on a server without secure enclaves (before SQL Server 2019) is now a clear resource conflict instead of a syntax error.
- Fixed: if recording the schema fingerprint fails after a deploy, the deploy now reports a warning (the changes are applied) instead of an unhandled exception, and the next `trek deploy` records the fingerprint even when nothing is pending. Unexpected database errors print one line instead of a stack trace.
- Fixed: `trek verify` said the schema "matches last deploy" when no fingerprint had been recorded; it now says none is recorded and drift was not checked.
- Fixed: `revert -y` printed "would revert" for each change before reverting.
- Fixed: on Windows, the MCP server's `add_change` and `rework_change` hung: looking up git's `user.name` for the plan's author left git waiting on the server's stdin. The lookup now gives git no input and gives up after 3 seconds.
- Fixed: on PostgreSQL 14.25, 15.20, 16.16, 17.12, 18.7 and later (the November 2026 releases for CVE-2026-6460), every table showed as drifted and `add --from-diff` scripted `~ column ...: options` changes. These releases store an internal `pg_attver` entry in each column's options, different in every database; trek now leaves out internal `pg_` options. Fingerprints recorded on earlier releases are unchanged.
- Fixed: `--connection-string` now connects exactly as the string says. The environment's `tls` settings no longer override its `Encrypt` and `TrustServerCertificate`, joining host, database and sign-in (an environment with `authentication: integrated` no longer turns a SQL login string into Windows sign-in).
- Fixed: `trek doctor` failed with "VIEW SERVER STATE permission was denied" for logins without that permission; it now reports the connection's encryption as unknown and the rest as usual.

## 0.3.0 (November 2026)

- A PostgreSQL provider, tested on PostgreSQL 12 through 18 (`init --provider postgresql`), with everything SQL Server has: certified plans, revert from stored scripts, environments, variables, bundles, `diff-schema`, `add --from-diff`, rework, repair and imports. psql scripts (`\i`, `\copy`, `\set`, `\if`, `COPY ... FROM STDIN`, `\gexec`) run without psql; `baseline --from sqitch` adopts databases Sqitch deployed.

## 0.2.0 (November 2026)

- `rework`, `repair` and `revert --repeatable` for fixing deployed changes.
- `bundle create` and `--bundle`: build once, deploy everywhere, with every hash checked.
- `diff-schema`, and `add --from-diff` to turn schema edits into a change with deploy and revert scripts.
- Imports from Flyway, DbUp, grate/RoundhousE and Sqitch, and `baseline --from` to adopt their databases.
- System-versioned tables and partitions in the schema fingerprint; lint rule 004.

## 0.1.0 (November 2026)

The first release.

- Named changes in `trek.plan`, merged with git's union driver.
- Deploy, revert and verify scripts, stored in the database at deploy time.
- SHA-256 hash certification with a chain id over the whole plan.
- SQL Server and Azure SQL provider: every Entra ID flow, SSH tunnels, Always Encrypted keys per environment.
- Environments in `trek.yaml`, variables, repeatables, baselines and schema drift detection.
- Open source under the MIT license, with contribution, security and conduct guides.
- The .NET tool is published to nuget.org from GitHub Actions with Trusted Publishing.
- Fixed: on Windows, Always Encrypted connections failed with "'MSSQL_' prefix is reserved" because the system key stores were registered on the connection.
