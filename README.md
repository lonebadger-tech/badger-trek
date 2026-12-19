# Badger Trek

[![ci](https://github.com/lonebadger-tech/badger-trek/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/lonebadger-tech/badger-trek/actions/workflows/ci.yml)
[![NuGet](https://img.shields.io/nuget/v/Badger.Trek.svg)](https://www.nuget.org/packages/Badger.Trek)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Free, open-source, cross-platform (Windows, macOS, Linux) database migrations with **real up and down**, **named changes instead of version numbers**, and **SHA-256 hash certification** of everything that reaches a database.

**Built for AI assistants:** every project gets an `AGENTS.md` and `trek ai-guide` prints the rules for each SQL dialect, so assistants write changes trek can certify. They can drive the plain CLI (`trek add`, `trek plan check --json`; nothing to set up) or, if you prefer, `trek mcp`, an MCP server for Claude Code, Claude Desktop, VS Code, Cursor and other clients. The MCP server only touches project files and never connects to a database: assistants draft, people deploy. See [AI assistants](#ai-assistants).

Providers: **SQL Server / Azure SQL**, **PostgreSQL** (`trek init --provider postgresql`), **MySQL** (`trek init --provider mysql`), **MariaDB** (`trek init --provider mariadb`), **Oracle** (`trek init --provider oracle`) and **SQLite** (`trek init --provider sqlite`). The engine is vendor-neutral: providers live in their own assemblies.

- **Documentation:** [lonebadger.tech/badger-trek](https://lonebadger.tech/badger-trek/) (also as Markdown for AI assistants: [llms.txt](https://www.lonebadger.tech/llms.txt))
- **Download:** [standalone binaries](https://lonebadger.tech/badger-trek/download/) or `dotnet tool install -g Badger.Trek`
- **License:** [MIT](LICENSE). © Lone Badger Tech, LLC.

## Why another migration tool?

| Problem in other tools | Badger Trek |
|---|---|
| Flyway charges for undo | `revert.sql` is first-class and free |
| Two developers both create `V12__...sql` | Changes are **named**; `trek.plan` is merged with git's union driver, so concurrent additions never conflict |
| Rollback depends on the scripts in your current checkout | Deploy, revert and verify scripts are **stored in the database** at deploy time; revert works from any branch or machine |
| Weak checksums (CRC32) or none (DbUp) | SHA-256 per change plus a **Merkle chain** over the plan: equal head hash = identical history |
| "Did someone hotfix prod?" | Schema fingerprint after every run; `trek verify` reports drift |
| "Five apps share this database" | `scope:` limits a project to its own schemas, tables or name patterns, so the others' deploys are not drift |
| Two pipelines deploying at once | Exclusive deploy lock (`sp_getapplock`) for the whole run |
| sqlcmd/Perl/JVM installs | One .NET tool, no shelling out |

## Install

```bash
dotnet tool install -g Badger.Trek
```

No .NET SDK? Self-contained executables for Windows, macOS and Linux are on the [download page](https://lonebadger.tech/badger-trek/download/).

**Coming from Badger SQL Migrate (`Badger.SqlMigrate`, 0.3.0 and earlier)?** Badger Trek is the same tool under a new name, and 0.4.0 is a clean break: it reads nothing the old tool wrote. Run `dotnet tool uninstall -g Badger.SqlMigrate`, install `Badger.Trek`, rename the project files to `trek.yaml` and `trek.plan` and the names inside the scripts to `trek`, and adopt each existing database with `trek baseline`. See the [0.4.0 release notes](https://lonebadger.tech/badger-trek/releases/#v0.4.0).

## Quick start

```bash
trek init -C db
trek add create-customer -C db
# edit db/changes/create-customer/deploy.sql, revert.sql, verify.sql
trek plan check -C db
trek status -C db
trek deploy -C db
```

A project looks like this:

```
db/
  trek.yaml                 # provider, connection profiles, variables
  trek.plan                 # ordered list of changes: the single source of ordering
  changes/
    create-customer/
      deploy.sql              # up
      revert.sql              # down (required unless the change is !irreversible)
      verify.sql              # optional: raise an error if deploy did not take effect
  repeatable/                 # views, procs, functions: re-applied when their hash changes
    views/vCustomer.sql
  environments/
    dev/seed.sql              # runs only in the dev environment
```

### The plan

```
create-customer                          @2026-11-03T14:10Z brock
add-customer-email [create-customer]     @2026-11-04T09:02Z alice
rebuild-fulltext !notx                   @2026-11-04T09:15Z bob   # runs outside a transaction
@release-1.4
```

- `[a b]` dependencies, `!notx` (no transaction), `!irreversible` (no revert), `# note`.
- `@tag` lines tag the change above; use them as `--to @release-1.4`.
- `trek init` adds `trek.plan merge=union` to `.gitattributes`. Run `trek plan check` in CI to catch duplicate names or broken dependencies after a merge.

### Commands

| Command | What it does |
|---|---|
| `init` | Create `trek.yaml`, `trek.plan`, folders, `.gitattributes`, `AGENTS.md` |
| `add <name> [-r dep] [--notx] [--irreversible]` | Scaffold a change and append it to the plan |
| `add <name> --from-diff [--shadow-env env]` | Generate the change from schema edits made in your database (compared with a shadow database built from the plan) |
| `tag <name>` | Tag the last change |
| `plan check` / `plan show` | Validate plan, folders and scripts (lint) / list hashes and chain ids. No database needed |
| `status [--exit-code]` | Plan vs database: pending, applied, edited, orphaned, certified |
| `deploy [--to x] [--dry-run] [--script file] [--ordering strict] [--reapply-repeatables]` | Deploy pending changes and repeatables; after a revert, or with `--reapply-repeatables`, every repeatable runs again |
| `revert --to x \| --last n \| --all [-y]` | Revert using the scripts stored in the database |
| `rebase --to x` | Revert to x, then redeploy to head |
| `revert --repeatable views/v.sql` | Put a repeatable back to its previous definition |
| `rework <change> [--as name]` | Add a change that supersedes a deployed one (copy of its deploy script; revert restores it) |
| `repair <change>… \| --all [--reason text]` | Accept harmless edits to deployed changes (e.g. a fixed revert.sql) without running SQL; re-certifies |
| `bundle create [-o file] [--no-config]` / `bundle verify <file>` | Hash-verified, byte-reproducible project bundle / check one |
| `diff-schema [--against env] [--exit-code] [--script file]` | What changed since the last deploy, or how two environments differ; SQL to turn one into the other |
| `verify` | Hash check, run verify scripts, detect schema drift |
| `log` | Deploy/revert/failure history from the database |
| `baseline --to x \| --from flyway\|dbup\|ef\|grate\|roundhouse\|sqitch\|sqlproj` | Adopt an existing database without running scripts (up to x, as far as the old tool's journal says, or everything a dacpac publish created) |
| `import flyway\|dbup\|grate\|sqitch <dir>` | Convert a Flyway, DbUp, grate/RoundhousE or Sqitch project into a new trek project: migrations, reverts, repeatables, variables, environments |
| `import ef <project dir \| up.sql>` | Convert Entity Framework Core migrations: each migration's `Up()` and `Down()` as SQL from `dotnet ef migrations script` (trek runs it for a project folder) |
| `import sqlproj <file.sqlproj>` | Convert an SSDT / SQL Database Project: one change per table, type or schema in dependency order, views/procedures/functions/triggers as repeatables, the post-deployment script and SqlCmdVariables |
| `convert schema --to <provider> --out <dir>` / `convert data --target <dir>` | Convert a live database between SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite, in any direction: a new project for the `--to` provider (tables, keys, indexes; views, routines and triggers translated, with `CONVERSION.md` listing what to review), then copy the rows and compare counts |
| `doctor` | Check config, Entra sign-in and connectivity; show resources |
| `env list` / `env show` | Environments (with templates) / one environment fully merged, secrets masked |
| `env status` / `env provision [--allow-destructive]` | Compare / create or rotate per-environment resources (Always Encrypted keys) |
| `vars` | Every variable for an environment with value and source |
| `render <change> [--kind revert]` | The exact SQL a script becomes for an environment |
| `auth clear` | Forget saved Entra sign-ins |
| `ai-guide` | Print the guide for AI assistants writing changes |
| `mcp` | MCP server over stdio for AI assistants: add changes, write scripts, check and lint, render. Project files only; never connects to a database |

Global options: `-C <dir>`, `--bundle <file>`, `-e <environment>`, `--var name=value`, `--connection-string`, `--claim-environment`, `--json`, `-v`, `--no-color`. Exit codes: `0` ok, `1` failure, `3` not up to date (`status --exit-code`) or schemas differ (`diff-schema --exit-code`).

### AI assistants

`trek init` writes an `AGENTS.md` that tells Claude, Copilot, Cursor and other assistants how to write changes trek can certify, and `trek ai-guide` prints the full guide ([docs/ai-guide.md](docs/ai-guide.md)). Assistants that run shell commands need nothing else: they use the CLI (`trek add`, `trek plan check --json`, `trek render`), and `--json` gives them machine-readable output. If you prefer MCP, `trek mcp -C db` exposes the same rules as tools, for example `claude mcp add trek -- trek mcp -C db`. The server only reads and writes project files: people still deploy.

### System-versioned tables and partitions

Write them in changes like any other schema. The schema fingerprint records system versioning (period columns, history table, retention) and partitioning (functions, boundaries, schemes, partitioned indexes); history tables SQL Server names itself fingerprint the same on every server. Lint rule TREK004 warns when a script turns `SYSTEM_VERSIONING` off without turning it back on. If a job maintains partitions, set `schemaFingerprint: { partitionBoundaries: ignore }` on that environment so its splits are not drift.

## Configuration

`trek.yaml` holds the provider, shared variables and named **environments**, as many as you need and named your way (dev, integration, qa, staging, preprod, prod...). Environments inherit from each other with `extends`; names starting with `_` are templates.

```yaml
provider: sqlserver
defaultEnvironment: dev
variables:
  AppRole: app_reader
  schemas:
    calc: calc_{env}                 # scripts can use {schemas.calc}
environments:
  _azure:
    database: App
    tls: { mode: strict }
    authentication: entraInteractive # browser sign-in with MFA; token cached between runs
    entra: { tenantId: 00000000-0000-0000-0000-000000000000 }
  dev:
    extends: _azure
    host: app-dev.database.windows.net
  prod:
    extends: _azure
    host: app-prod.database.windows.net
    protected: true                  # type the environment name (or --yes) to deploy
    allowRevert: false               # fix forward
    ordering: strict                 # exact plan order: certified history
    authentication: entraWorkloadIdentity
    connectionProperties:            # any SqlClient keyword
      Connect Retry Count: 3
    alwaysEncrypted:                 # per-environment CMK/CEK; scripts use the same CEK names everywhere
      columnMasterKeys:
        CMK_Prod: { keyStore: AZURE_KEY_VAULT, keyPath: "https://app-prod-kv.vault.azure.net/keys/cmk/0123" }
      columnEncryptionKeys:
        CEK_Customer: { columnMasterKey: CMK_Prod }
```

- **Authentication:** SQL logins, Windows/Kerberos, and every Entra ID flow: interactive and device code (MFA), default chain, managed identity, service principal (secret or certificate), workload identity, Azure CLI/PowerShell/azd, Azure Pipelines, environment, pre-acquired token, Entra Integrated and Entra Password. Sovereign clouds via `entra.authorityHost`.
- **Connection settings:** any SqlClient keyword under `connectionProperties`.
- **Always Encrypted:** column master keys and column encryption keys are provisioned per environment before changes run, with rotation and Key Vault, Windows stores or custom key store providers.
- **Variables:** `{env}`, `{db}`, `{change}`, `{deploy.utc}` and other built-ins, plus your own (nested, environment-specific, `--var`). `select * from [calc_{env}].[table1]` becomes `select * from [calc_test].[table1]` in test.
- **Safety:** the database remembers which environment owns it; prod settings pointed at a test database are refused.
- **Secrets:** `${env:NAME}` and `${file:path}`, resolved only for the environment in use.

Full reference: [docs/configuration.md](docs/configuration.md).

## How certification works

See [docs/methodology.md](docs/methodology.md). In short: every change's script hash is SHA-256 over its normalized deploy/revert/verify scripts (BOM stripped, CRLF→LF, so Windows and macOS checkouts agree). Each change's chain id is SHA-256 of `(provider, name, scriptHash, parentChainId)`. A database that received exactly the plan, in order, reports the same head chain id as `trek plan show`.

## Building

```bash
dotnet build
dotnet test
build/publish.sh        # release binaries for every platform, the .NET tool and SHA256SUMS into ./artifacts
build/mirror-release.sh # after a tagged release: copy its GitHub release files to the downloads container
```

The website pages are generated from `docs/website/` into the site repository:

```bash
python3 docs/website/build.py ../badger-platform/sites/lonebadger/site
```

The SQL Server conformance tests start SQL Server 2022 with Testcontainers (Docker required) or use `TREK_TEST_SQLSERVER=<connection string>`. They skip when neither is available.

Adding a database vendor: see [docs/writing-a-provider.md](docs/writing-a-provider.md).

## Repository layout

| Path | Contents |
|---|---|
| `src/Badger.Trek.Core` | Plan, hashing and certification, preprocessor, engine. No database driver |
| `src/Badger.Trek.Connectivity` | Entra ID tokens, SSH tunnels, secrets (vendor-neutral) |
| `src/Badger.Trek.Providers.SqlServer` | The SQL Server / Azure SQL provider |
| `src/Badger.Trek.Providers.PostgreSql` | The PostgreSQL provider (Npgsql) |
| `src/Badger.Trek.Cli` | The `trek` command and its MCP server (packaged as the `Badger.Trek` .NET tool) |
| `tests/` | Unit tests, the shared provider conformance suite, architecture tests |
| `samples/demo-db` | A runnable sample project |
| `docs/` | Configuration reference, methodology, provider guide, and the website generator (`docs/website/`) |
| `build/` | Release build (`publish.sh`) and upload (`upload-release.sh`) |

## Contributing

Bug reports, ideas and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first; everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md). Report security problems privately as described in [SECURITY.md](SECURITY.md), not in a public issue. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE) © Lone Badger Tech, LLC. Microsoft, SQL Server, Azure and Microsoft Entra are trademarks of the Microsoft group of companies; Badger Trek is not affiliated with or endorsed by Microsoft.
