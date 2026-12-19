# Contributing to Badger Trek

Thanks for helping. Bug reports, documentation fixes, new providers and features are all welcome.

## Before you start

- **Bugs:** open an [issue](https://github.com/lonebadger-tech/badger-trek/issues/new/choose) with `trek --version`, the command you ran, and the output of `trek doctor`. Remove passwords, tokens and server names you don't want public.
- **Features and larger changes:** open an issue first to agree on the approach, so a pull request doesn't go to waste.
- **Security problems:** don't open an issue. Follow [SECURITY.md](SECURITY.md).

## Building and testing

You need the [.NET 10 SDK](https://dotnet.microsoft.com/download). Docker is optional: it runs the SQL Server tests.

```bash
dotnet build
dotnet test
dotnet run --project src/Badger.Trek.Cli -- plan check -C samples/demo-db
```

- The SQL Server tests start SQL Server 2022 in Docker with Testcontainers (another version with `TREK_TEST_SQLSERVER_IMAGE=mcr.microsoft.com/mssql/server:2019-latest`), or use the server in `TREK_TEST_SQLSERVER=<connection string>`, such as LocalDB: `Server=(localdb)\MSSQLLocalDB;Integrated Security=true;TrustServerCertificate=true`. The PostgreSQL tests do the same with `TREK_TEST_POSTGRES_IMAGE` and `TREK_TEST_POSTGRES`. Without Docker or a connection string they're skipped. The SQLite tests need nothing; to run them against another SQLite library instead of the built-in engine, set `TREK_SQLITE_LIBRARY` to its path (`libsqlite3.so.0`, `sqlite3.dll`; trek itself honors it too), and `TREK_TEST_SQLITE_VERSION` to the version it must report. CI runs them on the SQLite of AlmaLinux 8 and 9, Ubuntu 22.04 and 24.04 and Debian 12.
- Warnings are errors (`TreatWarningsAsErrors`), so the build must be clean.
- `tests/Badger.Trek.ArchitectureTests` fails the build if the engine, connectivity or CLI reference a database driver directly. Vendor code belongs in a provider.

## Pull requests

1. Fork the repository and branch from `main`. Pull requests target `main`.
2. Keep each pull request to one change, with tests for new behavior and bug fixes.
3. Update the documentation with the code:
   - `README.md` and `docs/` for repository docs.
   - `docs/website/` for the website pages (they're generated from there). Preview them with `python3 docs/website/build.py <empty folder>`.
   - `CHANGELOG.md`, under **Unreleased**.
4. Make sure `dotnet build` and `dotnet test` pass.
5. A maintainer reviews it. CI doesn't start on its own for contributors' pull requests: a maintainer reads the changes and approves each workflow run (again after new pushes). It builds and tests on Windows, macOS and Linux, then runs the database tests against every supported version: SQL Server 2016 SP1 (LocalDB), 2017, 2019, 2022 and 2025, and PostgreSQL 12 to 18. `dev` and `main` only accept a pull request once all of it passes.

By submitting a pull request you agree that your contribution is licensed under the [MIT license](LICENSE), like the rest of the project.

## Compatibility rules

These are what make certification trustworthy, so changes to them need extra care and discussion in an issue first:

- **Script hashes and chain ids** ([docs/methodology.md](docs/methodology.md)): changing how they're computed changes every existing database's history. Never change them silently.
- **Journal tables:** schema changes need a migration path for databases deployed by earlier versions.
- **`trek.yaml` and `trek.plan`:** existing files must keep working. Deprecate before removing.
- **`--json` output and exit codes:** pipelines parse them.

## Adding a database provider

See [docs/writing-a-provider.md](docs/writing-a-provider.md). A provider is done when it passes the shared conformance suite in `tests/Badger.Trek.Providers.Testing`.

## Releases

Maintainers release by pushing a `v<version>` tag on `main`: `.github/workflows/release.yml` builds every platform, publishes the .NET tool to nuget.org and creates the GitHub release. The package's release notes on nuget.org and the GitHub release's notes are that version's section of `CHANGELOG.md` followed by the link to the website's release notes (`build/release-notes.sh`), so the release fails when the changelog has no section for the version. Then `build/mirror-release.sh` copies those exact files to the downloads container and `python3 docs/website/build.py ../badger-platform/sites/lonebadger/site` regenerates the download page from their `SHA256SUMS`, so every published hash matches. Don't upload a local build for a release: builds aren't byte-for-byte reproducible.
