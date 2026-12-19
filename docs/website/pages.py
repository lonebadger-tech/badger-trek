"""Content for the overview, download, releases, comparison and examples pages."""
import html
import os
import re

from build import BASE, DOWNLOAD_BASE, REPO, RELEASE_DATE, VERSION, Page, code, sh, sql, yaml
import docs_pages


def all_pages(artifacts):
    return [home(), download(artifacts), releases(), compare(), examples(), license_page(), *docs_pages.pages()]


# ---------------------------------------------------------------- license

def license_page():
    # The repository's LICENSE, the same text that ships in every download.
    with open(os.path.join(REPO, "LICENSE"), encoding="utf-8") as f:
        text = f.read().split("\n", 2)[2].strip()  # drop the title line; the page heading replaces it
    # Unwrap the file's hard line breaks: one paragraph per block (one line per item, if it has numbered items).
    paragraphs = []
    for block in text.split("\n\n"):
        items = []
        for line in block.splitlines():
            if not items or re.match(r"\s*(\d+|[a-z])\. ", line):
                items.append(line.strip())
            else:
                items[-1] += " " + line.strip()
        paragraphs.append("<p>" + "<br>".join(html.escape(i) for i in items) + "</p>")
    body = "\n".join(paragraphs)
    return Page("license/", "Badger Trek license (MIT)", "Badger Trek is free software under the MIT license.", body, heading="License", lede="Badger Trek is open source under the MIT license.")


# ---------------------------------------------------------------- home

def home():
    body = f"""
<div class="hero">
  <img class="icon" src="{BASE}/icon.svg" alt="Badger Trek icon">
  <div>
    <h1>Badger Trek</h1>
    <p class="lede">Database migrations for SQL Server, Azure SQL, PostgreSQL, MySQL, MariaDB, Oracle and SQLite that you can prove, and that your AI assistant can write. Free, cross-platform, with real up <em>and</em> down.</p>
    <div class="actions">
      <a class="button primary" href="{BASE}/download/">Download {VERSION}</a>
      <a class="button" href="{BASE}/docs/quick-start/">Quick start</a>
      <a class="button" href="{BASE}/docs/ai/">Use it with AI</a>
      <a class="button" href="{BASE}/examples/">Examples</a>
    </div>
  </div>
</div>

<section class="ai-band" aria-labelledby="ai">
  <h2 id="ai">Built for AI assistants</h2>
  <p>Claude, Copilot, Cursor and Codex write good SQL, but not trek's rules: a named change in the plan, a revert for every deploy, never editing what is already deployed. Badger Trek gives them the rules and checks their work, through the command line or MCP: your choice.</p>
  <ul>
    <li><strong>The CLI, nothing to set up.</strong> An assistant that runs shell commands (Claude Code, Codex, Cursor, Copilot's agent mode) works with <code>trek</code> as it is: <code>trek add</code> creates a change and its scripts, <code>trek plan check --json</code> returns every lint finding with its code, file and line, and <code>trek render</code> shows the SQL an environment will get. No server, no config, and you see each command it runs.</li>
    <li><strong>AGENTS.md in every project.</strong> <code>trek init</code> and <code>trek import</code> write the rules for your database, and the commands to use, where assistants read them on their own; <code>trek ai-guide</code> prints the full guide for the installed version.</li>
    <li><strong>Or the MCP server.</strong> For assistants that prefer tools, or can't run commands, <code>trek mcp</code> lets Claude Code, Claude Desktop, VS Code, Cursor and other MCP clients do the same through tools: add changes with their deploy, revert and verify scripts, write views and procedures, lint SQL and run <code>plan check</code>, with a guide resource and a <code>write-migration</code> prompt.</li>
    <li><strong>Docs in Markdown.</strong> Every page of this site is also Markdown (add <code>index.md</code> to its address), listed in <a href="/llms.txt">llms.txt</a>.</li>
    <li><strong>Assistants draft, people deploy.</strong> The MCP server reads and writes project files only: it never connects to a database or needs a password. Lint codes with file and line tell the assistant what to fix, and hash certification flags any change edited after it was deployed.</li>
  </ul>
  <p>With the CLI, install trek and ask for a change in plain words: <code>AGENTS.md</code> points the assistant at the commands. To use MCP instead, add the server once (Claude Code, from the repository root):</p>
{sh('''# CLI: nothing to add. The assistant runs, for example:
trek add add-customer-email --requires create-customer -C db
trek plan check --json -C db

# MCP: register the server instead
claude mcp add trek -- trek mcp -C db''')}
  <p><a href="{BASE}/docs/ai/">CLI or MCP, and setting up Claude Desktop, Cursor and VS Code →</a></p>
</section>

<div class="features">
  <div><h3>SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite</h3><p>One tool for SQL Server 2019 and later and Azure SQL, PostgreSQL 15 to 18, MySQL 8.4 and 9.7, MariaDB 10.11 to 12.3, Oracle 19c and 26ai, and SQLite 3.26 and later. SQLite has its engine built in: a database file, nothing to install. <a href="{BASE}/docs/sqlite/">SQLite</a> · <a href="{BASE}/docs/converting/">Convert between them</a></p></div>
  <div><h3>Named changes, no collisions</h3><p>Changes have names, not version numbers. The plan file merges with git's union driver, so two developers adding changes the same day never collide.</p></div>
  <div><h3>Hash-certified</h3><p>SHA-256 per change and a hash chain over the whole plan. Same head hash means byte-identical history on every machine and environment.</p></div>
  <div><h3>Real down, for free</h3><p>Revert scripts are first-class. They are stored in the database at deploy time, so rollback works from any branch, even after the change is gone.</p></div>
  <div><h3>Your environments, your names</h3><p>As many as you need, named your way: dev, integration, qa, staging, preprod, uat, prod or anything else. Inheritance, protected environments, fix-forward production, and a database that remembers which environment owns it.</p></div>
  <div><h3>Every Entra ID flow</h3><p>Browser and device code with MFA (cached between runs), managed identity, service principals, workload identity, Azure CLI and pipelines for Azure SQL, Azure Database for PostgreSQL and MySQL; plus passwords, Windows and Kerberos auth, client certificates and Oracle wallets.</p></div>
  <div><h3>SQL Server Always Encrypted</h3><p>Scripts use the same key names everywhere; each environment brings its own column master keys. Badger Trek provisions and rotates them.</p></div>
  <div><h3>Variables that render</h3><p><code>[calc_{{env}}]</code> becomes <code>[calc_test]</code> in test. Built-ins, nested variables, per-environment values, and a hash of the SQL that actually ran.</p></div>
  <div><h3>Safe by default</h3><p>A deploy lock for concurrent pipelines, transactional changes with verify scripts, a linter for each SQL dialect, drift detection, and edited-after-deploy detection.</p></div>
  <div><h3>One binary, any OS</h3><p>Windows, macOS and Linux (x64 and Arm), or a .NET tool. No Java, no Perl, no sqlcmd. Connects through SSH bastions too.</p></div>
</div>

<h2>How it works</h2>
<p>A project is a folder with a <code>trek.plan</code> (the order), one folder per change with <code>deploy.sql</code>, <code>revert.sql</code> and an optional <code>verify.sql</code>, and a <code>trek.yaml</code> describing your environments.</p>
{code('''db/
  trek.yaml              environments, authentication, variables, keys
  trek.plan              one change per line, in deploy order
  changes/
    create-customer/
      deploy.sql           up
      revert.sql           down
      verify.sql           proves the deploy worked (optional)
  repeatable/              views, procedures, functions: re-applied when changed
  environments/dev/        scripts that run only in dev (seed data)''')}
{sh('''trek add add-customer-email --requires create-customer
trek deploy -e test
trek status -e prod
trek revert --to create-customer -e test''')}
<p>Every deploy records the script hashes, who ran it, where, and a hash chain that certifies the order. <code>trek status</code> tells you when a database is <strong>certified</strong>: it received exactly the plan, in order, byte for byte.</p>

<h2>Why another migration tool?</h2>
<p>Flyway charges for undo and collides when two branches pick the same version number. DbUp only goes up and ignores edited scripts. SSDT computes a different script on each machine. Sqitch has the right model but a Perl install and weak SQL Server support. Badger Trek keeps the best ideas of each and fixes the gaps. <a href="{BASE}/compare/">See the comparison →</a></p>

<p><a href="{BASE}/docs/">Documentation</a> · <a href="{BASE}/examples/">Example scripts</a> · <a href="{BASE}/download/">Download</a> · <a href="{BASE}/releases/">What's new</a> · <a href="https://github.com/lonebadger-tech/badger-trek">Source on GitHub</a></p>
"""
    return Page("", "Badger Trek: hash-certified SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite migrations, built for AI assistants", "Free, cross-platform, hash-certified database migrations for SQL Server, Azure SQL, PostgreSQL, MySQL, MariaDB, Oracle and SQLite with real up and down, named changes, environments, Entra ID and Always Encrypted, and AGENTS.md, a JSON-speaking CLI and an MCP server so AI assistants write changes trek can certify.", body)


# ---------------------------------------------------------------- download

DOWNLOADS = [
    ("Windows x64", "win-x64", "zip"),
    ("Windows Arm64", "win-arm64", "zip"),
    ("macOS Apple silicon", "osx-arm64", "tar.gz"),
    ("macOS Intel", "osx-x64", "tar.gz"),
    ("Linux x64 (glibc)", "linux-x64", "tar.gz"),
    ("Linux Arm64 (glibc)", "linux-arm64", "tar.gz"),
    ("Linux x64 (Alpine / musl)", "linux-musl-x64", "tar.gz"),
    ("Any OS with .NET 10 runtime", "portable", "zip"),
]


def size(n):
    return f"{n / 1024 / 1024:.0f} MB" if n else ""


def download(artifacts):
    rows = []
    for label, rid, ext in DOWNLOADS:
        name = f"badger-trek-{VERSION}-{rid}.{ext}"
        digest, n = artifacts.get(name, ("", 0))
        rows.append(f'<tr><td>{label}</td><td><a href="{DOWNLOAD_BASE}/{name}">{name}</a></td><td>{size(n)}</td>'
                    f'<td><code title="{digest}">{digest[:16]}{"…" if digest else ""}</code></td></tr>')
    tool = f"Badger.Trek.{VERSION}.nupkg"
    tool_digest, tool_size = artifacts.get(tool, ("", 0))
    rows.append(f'<tr><td>.NET tool package</td><td><a href="{DOWNLOAD_BASE}/{tool}">{tool}</a></td><td>{size(tool_size)}</td>'
                f'<td><code title="{tool_digest}">{tool_digest[:16]}{"…" if tool_digest else ""}</code></td></tr>')

    body = f"""
<p class="lede">Version {VERSION} · {RELEASE_DATE} · <a href="{BASE}/license/">MIT license</a></p>

<h2>.NET tool</h2>
<p>If you have the .NET 10 SDK, this is the easiest way to install and update:</p>
{sh('''dotnet tool install --global Badger.Trek
trek --version''')}
<p>Update with <code>dotnet tool update --global Badger.Trek</code>. To pin a version for a repository, use a local tool manifest:</p>
{sh(f'''dotnet new tool-manifest
dotnet tool install Badger.Trek --version {VERSION}
dotnet trek status''')}

<h2>Standalone binaries</h2>
<p>Self-contained single-file executables: nothing else to install. Each archive contains <code>trek</code> (or <code>trek.exe</code>), the license and the readme.</p>
<table class="downloads">
<thead><tr><th>Platform</th><th>File</th><th>Size</th><th>SHA-256</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
<p>All hashes: <a href="{DOWNLOAD_BASE}/SHA256SUMS">SHA256SUMS</a>. Hover a hash for the full value.</p>

<h3>macOS</h3>
{sh(f'''curl -LO {DOWNLOAD_BASE}/badger-trek-{VERSION}-osx-arm64.tar.gz
tar -xzf badger-trek-{VERSION}-osx-arm64.tar.gz
xattr -d com.apple.quarantine trek   # downloaded with a browser? clear Gatekeeper's quarantine flag
sudo mv trek /usr/local/bin/
trek --version''')}
<p class="note">The macOS binaries are signed ad hoc but not notarized, so a copy downloaded with a browser needs the <code>xattr</code> line above (or right-click › Open once). The .NET tool has no such step.</p>

<h3>Linux</h3>
{sh(f'''curl -LO {DOWNLOAD_BASE}/badger-trek-{VERSION}-linux-x64.tar.gz
tar -xzf badger-trek-{VERSION}-linux-x64.tar.gz
sudo mv trek /usr/local/bin/''')}
<p>Use the <code>linux-musl-x64</code> build on Alpine. Integrated (Kerberos) authentication needs the system's GSSAPI library (<code>libgssapi-krb5-2</code> on Debian/Ubuntu, <code>krb5-libs</code> on RHEL, <code>krb5</code> on Alpine).</p>

<h3>Windows</h3>
{code(f'''Invoke-WebRequest {DOWNLOAD_BASE}/badger-trek-{VERSION}-win-x64.zip -OutFile trek.zip
Expand-Archive trek.zip -DestinationPath "$env:LOCALAPPDATA\\trek"
# add %LOCALAPPDATA%\\trek to PATH, then:
trek --version''', "powershell")}

<h3>Verify a download</h3>
<p>A migration tool that certifies hashes should be verifiable itself:</p>
{sh(f'''curl -LO {DOWNLOAD_BASE}/SHA256SUMS
shasum -a 256 --check --ignore-missing SHA256SUMS      # macOS
sha256sum --check --ignore-missing SHA256SUMS          # Linux''')}
{code(f'''(Get-FileHash badger-trek-{VERSION}-win-x64.zip -Algorithm SHA256).Hash   # Windows: compare with SHA256SUMS''', "powershell")}

<h2>Build from source</h2>
{sh('''git clone https://github.com/lonebadger-tech/badger-trek
cd badger-trek
dotnet test                 # SQL Server tests use Docker (Testcontainers) and skip without it
build/publish.sh            # all of the files above, into ./artifacts''')}
<p>Next: <a href="{BASE}/docs/quick-start/">Quick start</a>.</p>
"""
    return Page("download/", "Download Badger Trek", "Download Badger Trek for Windows, macOS and Linux, or install it as a .NET tool.", body, heading="Download", wide=True)


# ---------------------------------------------------------------- releases

def releases():
    body = f"""
<section class="release" id="v{VERSION}">
  <h2>Version {VERSION} <span class="date">{RELEASE_DATE}</span></h2>
  <h3>Scope in generated changes</h3>
  <ul>
    <li><code>trek add --from-diff</code> and <code>trek diff-schema --script</code> apply <code>scope</code> to schemas and to objects that belong to no schema, so they no longer script another project's schema, sequences, types, partition functions or PostgreSQL extensions</li>
    <li><code>trek diff-schema</code> warns when the recorded schema was captured under a different scope</li>
  </ul>
</section>

<section class="release" id="v0.9.0">
  <h2>Version 0.9.0 <span class="date">December 2026</span></h2>
  <h3>Several projects in one database</h3>
  <ul>
    <li><code>scope:</code> in <code>trek.yaml</code> limits a project to the part of a database it owns: <code>include</code> and <code>exclude</code> lists of name patterns such as <code>billing</code>, <code>dbo.Billing_*</code> or <code>app.Order*</code>. <code>trek verify</code>, <code>trek diff-schema</code> and generated changes then see only those objects, so another project's deploy to the same database is no longer reported as drift. See <a href="{BASE}/docs/drift/#scope">Schema drift</a></li>
    <li>It works on every database and is not tied to schemas: projects can own a schema each, a table prefix, or separate tables in a schema they share</li>
    <li>After the scope changes, the next deploy records the fingerprint again, even with nothing to deploy</li>
  </ul>
</section>

<section class="release" id="v0.8.2">
  <h2>Version 0.8.2 <span class="date">December 2026</span></h2>
  <h3>Repeatables after a revert</h3>
  <ul>
    <li>The first deploy after <code>trek revert</code> of a change runs every repeatable again. Before, a view, procedure or function that a revert script dropped stayed missing, because its repeatable had not changed</li>
    <li><code>trek deploy --reapply-repeatables</code> runs every repeatable again on request, for objects dropped outside trek</li>
  </ul>
</section>

<section class="release" id="v0.8.1">
  <h2>Version 0.8.1 <span class="date">December 2026</span></h2>
  <h3>Security updates</h3>
  <ul>
    <li>Built with .NET 10.0.16, Microsoft's December 2026 security update. The standalone downloads include that runtime. The .NET tool and the portable build use the .NET 10 runtime installed on the machine: update it to 10.0.16 to get the same fixes</li>
    <li>Dependencies updated to their latest patch releases: Microsoft.Data.SqlClient 7.1.2, Npgsql 10.0.4, Microsoft.Data.Sqlite 10.0.16, System.Security.Cryptography.Pkcs 10.0.16, SSH.NET 2026.0.1, System.CommandLine 2.0.16 and YamlDotNet 18.1.1</li>
  </ul>
</section>

<section class="release" id="v0.8.0">
  <h2>Version 0.8.0 <span class="date">November 2026</span></h2>
  <h3>Converting: PL/SQL</h3>
  <ul>
    <li><code>trek convert</code> translates Oracle functions, procedures and triggers to PL/pgSQL, and PostgreSQL's to PL/SQL, statement by statement, so converted projects no longer arrive with their code commented out. SQL Server's T-SQL reaches Oracle, and Oracle's PL/SQL reaches SQL Server, by way of PL/pgSQL. See <a href="{BASE}/docs/converting/#oracle">Converting: Oracle</a></li>
    <li>The differences are bridged, not just the syntax: <code>SELECT INTO</code> with no row (an error in Oracle, NULL in PostgreSQL), <code>RAISE_APPLICATION_ERROR</code> numbers kept as SQLSTATEs (<code>-20001</code> is <code>TK001</code>), <code>SQL%ROWCOUNT</code> and <code>FOUND</code>, <code>:NEW</code> and <code>NEW</code>, <code>INSERTING</code> and <code>TG_OP</code>, and statement triggers over transition tables as row triggers</li>
    <li>Packages, pipelined functions, compound triggers and <code>BULK COLLECT</code> are still written commented out for review</li>
  </ul>
  <h3>Oracle</h3>
  <ul>
    <li>A procedure, function, package, trigger or type that does not compile now fails the deploy with Oracle's errors. Oracle creates such an object INVALID and reports success, so deploys used to go on with it</li>
  </ul>
</section>

<section class="release" id="v0.7.1">
  <h2>Version 0.7.1 <span class="date">November 2026</span></h2>
  <h3>Moving from other tools</h3>
  <ul>
    <li><code>trek import dbup --provider oracle</code> and <code>trek import grate --provider oracle</code> make Oracle projects, and <code>trek baseline --from dbup</code> and <code>--from grate</code> adopt Oracle databases those tools manage: DbUp's <code>SCHEMAVERSIONS</code> and grate's <code>GRATE_SCRIPTSRUN</code> in the environment's schema. grate's hashes are checked as on the other databases. See <a href="{BASE}/docs/importing/#dbup">DbUp</a> and <a href="{BASE}/docs/importing/#grate">grate</a></li>
    <li>Generated changes and <code>convert schema</code> leave grate's Oracle tables out</li>
  </ul>
</section>

<section class="release" id="v0.7.0">
  <h2>Version 0.7.0 <span class="date">November 2026</span></h2>
  <h3>Oracle</h3>
  <ul>
    <li><code>trek init --provider oracle</code>, for Oracle Database 19c and 26ai, the long-term releases in Oracle's Premier Support (26ai, through Oracle Database Free, is tested on every build; 19c is covered by <code>oracle.minVersion</code>, and lint TREK008 flags SQL only 26ai runs). Deploy, revert, verify, repeatables, bundles, the schema fingerprint and <code>diff-schema</code> work as on the other databases. See <a href="{BASE}/docs/oracle/">Oracle</a></li>
    <li>trek deploys to the login's schema, or to <code>schema</code>, and keeps its journal there in <code>TREK_*</code> tables. Oracle commits DDL as it runs, so changes run without a transaction</li>
    <li>Scripts are read as SQL*Plus reads them: <code>;</code> ends a statement, a line holding <code>/</code> ends a PL/SQL block, SQL*Plus settings such as <code>PROMPT</code> and <code>SET</code> are skipped, and <code>EXEC</code> works</li>
    <li>Connect by host and service name, EZConnect, a TNS alias or a descriptor, over TCPS with a wallet or through an SSH tunnel</li>
    <li><code>trek add --from-diff</code> and <code>diff-schema --script</code> write Oracle changes, with a temporary user on the same server as the shadow</li>
  </ul>
  <h3>Converting</h3>
  <ul>
    <li><code>trek convert</code> moves an Oracle schema to SQL Server, PostgreSQL, MySQL, MariaDB or SQLite, and any of them to Oracle: types mapped for 19c, names upper-cased (<code>--names upper</code>, new), identities and sequences continued past the copied rows, and views translated (<code>NVL</code>, <code>DECODE</code>, <code>ROWNUM</code>, <code>(+)</code> joins, <code>LISTAGG</code> ...). PL/SQL and PL/pgSQL are written commented out for review, for now. See <a href="{BASE}/docs/converting/#oracle">Converting</a></li>
  </ul>
  <h3>Moving from other tools</h3>
  <ul>
    <li><code>trek import flyway --provider oracle</code>, <code>trek import sqitch</code> (engine <code>oracle</code>) and <code>trek import ef</code> (Oracle.EntityFrameworkCore) make Oracle projects. Flyway's <code>jdbc:oracle:thin:</code> URLs become environments</li>
    <li><code>trek baseline --from flyway</code>, <code>--from sqitch</code> and <code>--from ef</code> adopt Oracle databases those tools manage, reading their journals in the environment's schema. See <a href="{BASE}/docs/importing/">Moving from other tools</a></li>
  </ul>
  <h3>Also</h3>
  <ul>
    <li><code>THIRD-PARTY-NOTICES.md</code> ships with the package and the downloads, with the terms of Oracle's ODP.NET driver</li>
    <li>Fixed: <code>trek init</code> ends the files it writes with a newline</li>
  </ul>
</section>

<section class="release" id="v0.6.0">
  <h2>Version 0.6.0 <span class="date">November 2026</span></h2>
  <h3>MySQL</h3>
  <ul>
    <li><code>trek init --provider mysql</code>, for MySQL 8.4 and 9.7, the LTS releases still supported. Deploy, revert, verify, repeatables, bundles, the schema fingerprint and <code>diff-schema</code> work as on the other databases. MySQL commits DDL as it runs, so changes run without a transaction and are recorded only when all of them ran. Scripts are split like the <code>mysql</code> client, with <code>DELIMITER</code> around stored program bodies. See <a href="{BASE}/docs/mysql/">MySQL</a></li>
    <li><code>trek add --from-diff</code> and <code>diff-schema --script</code> write MySQL changes, with <code>ALTER TABLE</code> for tables and a shadow database on the same server</li>
  </ul>
  <h3>MariaDB</h3>
  <ul>
    <li><code>trek init --provider mariadb</code>, for MariaDB 10.11, 11.4, 11.8 and 12.3, the LTS releases still supported: the MySQL provider in MariaDB mode, with sequences in the fingerprint. A <code>mysql</code> environment that turns out to be MariaDB, or the other way round, stops with the provider to use. See <a href="{BASE}/docs/mariadb/">MariaDB</a></li>
  </ul>
  <h3>Converting</h3>
  <ul>
    <li><code>trek convert</code> moves MySQL and MariaDB databases to and from SQL Server, PostgreSQL, SQLite and each other: types, keys, indexes, views and data. Functions, procedures and triggers are written commented out for review, for now. See <a href="{BASE}/docs/converting/#mysql">Converting</a></li>
    <li><code>trek convert schema</code> always needs <code>--to</code> (breaking): no pair of providers is a default any more</li>
    <li>Fixed: converting into SQL Server with sequences no longer makes <code>trek verify</code> report drift; the target's default schema is no longer created or dropped; a view that calls a routine which could not be translated is commented out with it</li>
  </ul>
</section>

<section class="release" id="v0.5.0">
  <h2>Version 0.5.0 <span class="date">November 2026</span></h2>
  <h3>Supported database versions (breaking)</h3>
  <ul>
    <li>trek now supports, and tests, only database versions their vendor or distribution still supports: <strong>SQL Server 2019 or later</strong> (was 2016 SP1), <strong>PostgreSQL 15 or later</strong> (was 12; 12, 13 and 14 have reached their end of life), and SQLite 3.26 or later as before (RHEL 8 is supported until 2029). Azure SQL is unaffected</li>
    <li><code>trek doctor</code> says when a SQL Server or PostgreSQL server is older than that</li>
  </ul>
  <h3>Entity Framework Core</h3>
  <ul>
    <li><code>trek import ef</code> turns EF Core migrations into a trek project: one change per migration, with <code>Up()</code> as the deploy script and <code>Down()</code> as the revert. Point it at the project that holds the migrations and trek runs <code>dotnet ef migrations script</code> for both directions, or give it the scripts. The provider comes from the SQL, for SQL Server, PostgreSQL and SQLite</li>
    <li><code>trek baseline --from ef</code> adopts databases EF already migrated, by reading their <code>__EFMigrationsHistory</code>. See <a href="{BASE}/docs/importing/#ef">Moving from other tools</a></li>
  </ul>
  <h3>Converting to SQLite</h3>
  <ul>
    <li><code>trek convert schema --to sqlite</code> writes SQL that SQLite 3.26 runs: PostgreSQL's JSON operators become <code>json_extract</code>, <code>NULLS LAST</code> an <code>IS NULL</code> sort key, aggregate <code>FILTER</code> a <code>CASE</code>, <code>RIGHT JOIN</code> a <code>LEFT JOIN</code>, and <code>UPDATE ... FROM</code> in triggers correlated subqueries. What has no older form is marked for review</li>
    <li><code>trek convert data</code> into SQLite with a relative <code>database:</code> finds the file the converted project was deployed to, and stops instead of loading into or creating the wrong one</li>
  </ul>
</section>

<section class="release" id="v0.4.1">
  <h2>Version 0.4.1 <span class="date">November 2026</span></h2>
  <h3>Upgrading from Badger SQL Migrate</h3>
  <ul>
    <li>A database deployed by Badger SQL Migrate no longer looks empty to trek. 0.4.0 found no trek journal in it, showed every change as pending, and a deploy would have run them all again. trek now stops with the SQL that moves the old journal to the <code>trek</code> state schema once, keeping the full history, or suggests <code>stateSchema: bsm</code>. trek still reads nothing from the old journal itself</li>
    <li>A folder with <code>bsm.yaml</code> and no <code>trek.yaml</code> gets the rename steps instead of "run trek init"</li>
    <li>New page: <a href="{BASE}/docs/upgrading/">Upgrading from Badger SQL Migrate</a>. Moving the journal replaces the 0.4.0 advice to adopt each database with <code>trek baseline</code></li>
    <li>The nuget.org package page and <code>trek ai-guide</code> now explain the rename</li>
  </ul>
</section>

<section class="release" id="v0.4.0">
  <h2>Version 0.4.0 <span class="date">November 2026</span></h2>
  <h3>Renamed to Badger Trek (breaking)</h3>
  <ul>
    <li>Badger SQL Migrate is now <strong>Badger Trek</strong>: the command is <code>trek</code>, the NuGet package <code>Badger.Trek</code> (<code>Badger.SqlMigrate</code> is deprecated), the repository <code>lonebadger-tech/badger-trek</code>. Project files are <code>trek.yaml</code> and <code>trek.plan</code>, the journal schema <code>trek</code> (<code>trek_*</code> tables on SQLite), script directives <code>-- trek:</code>, variables <code>{{trek.*}}</code>, environment variables <code>TREK_*</code>, the home folder <code>~/.trek</code>, and lint codes <code>TREK001</code> and up</li>
    <li>There is no backwards compatibility: trek reads nothing from 0.3.0 and earlier, and a database deployed by an earlier version has no trek journal. To move over, run <code>dotnet tool uninstall -g Badger.SqlMigrate</code> and <code>dotnet tool install -g Badger.Trek</code>, rename the project files and the names inside the scripts, and adopt each existing database with <code>trek baseline</code></li>
  </ul>
  <h3>SQLite</h3>
  <ul>
    <li>A SQLite provider (<code>trek init --provider sqlite</code>): database files with the engine built in, nothing to install. Statement splitting as the <code>sqlite3</code> shell does it, a file lock for the whole deploy, a schema fingerprint, and <code>add --from-diff</code> / <code>diff-schema --script</code> that use <code>ALTER TABLE</code> where SQLite can and the documented table rebuild where it cannot. Imports and Sqitch/Flyway projects map to it</li>
    <li>Works with SQLite 3.26 and later. <code>sqlite.minVersion</code> in <code>trek.yaml</code> is the oldest SQLite that opens the project's databases, and lint TREK008 warns about SQL newer than that. On Linux systems older than glibc 2.33 (RHEL 8, Ubuntu 20.04, Debian 11) trek uses the system's libsqlite3; <code>TREK_SQLITE_LIBRARY</code> picks one explicitly and <code>trek doctor</code> shows which is in use</li>
    <li><strong>Behaviour change:</strong> with the default <code>minVersion: "3.26"</code>, <code>add --from-diff</code> drops a column by rebuilding the table instead of <code>ALTER TABLE ... DROP COLUMN</code>. Set <code>minVersion: "3.35"</code> to keep the old output</li>
  </ul>
  <h3>Converting databases</h3>
  <ul>
    <li><code>trek convert schema</code> turns a live SQL Server, PostgreSQL, MySQL, MariaDB, Oracle or SQLite database into a new trek project for another of them: types mapped, views, functions, procedures and triggers translated, and every uncertain spot marked for review and listed in <code>CONVERSION.md</code>. See <a href="{BASE}/docs/converting/">Converting databases</a></li>
    <li><code>trek convert data</code> then copies the rows (bulk copy, <code>COPY</code> or prepared inserts) and compares row counts</li>
  </ul>
  <h3>AI assistants</h3>
  <ul>
    <li><code>trek mcp</code> is a Model Context Protocol server for Claude Code, Claude Desktop, VS Code, Cursor and other MCP clients: tools to add changes with their scripts, set <code>!notx</code>, rework, write repeatables, run <code>plan check</code> with lint codes, lint SQL and render scripts. It reads and writes project files only and never connects to a database</li>
    <li>A guide for AI assistants (<code>trek ai-guide</code>, and the <a href="{BASE}/docs/ai/">AI assistants</a> page): how to write deploy, revert and verify scripts that trek certifies, for SQL Server and PostgreSQL</li>
    <li><code>trek init</code> and <code>trek import</code> write an <code>AGENTS.md</code> into new projects (<code>--no-agents-file</code> to skip)</li>
    <li><code>--json</code> output for <code>add</code>, <code>rework</code>, <code>tag</code>, <code>init</code> and <code>render</code>; <code>plan check --json</code> lists each lint finding with its code, file and line</li>
    <li><code>vars</code> and <code>render</code> no longer need the environment's password or other sign-in secrets</li>
  </ul>
  <h3>Fixes</h3>
  <ul>
    <li><code>--connection-string</code> is used as given: the environment's user, password, authentication and <code>tls</code> settings no longer override the ones in the string</li>
    <li>SQL Server 2016: deploy, verify, <code>add --from-diff</code>, Always Encrypted keys and <code>convert data</code> no longer fail on columns and functions added in later versions; temporal tables fingerprint the same on 2016 and later</li>
    <li>PostgreSQL 14.25, 15.20, 16.16, 17.12, 18.7 and later: every table no longer shows as drifted (internal <code>pg_attver</code> column options are left out)</li>
    <li>On Windows, the MCP server's <code>add_change</code> and <code>rework_change</code> no longer hang looking up git's user name</li>
    <li>A failure recording the schema fingerprint after a deploy is a warning, and the next deploy records it; <code>trek verify</code> says when no fingerprint is recorded instead of reporting a match</li>
    <li><code>trek doctor</code> works for logins without VIEW SERVER STATE; <code>revert -y</code> no longer prints "would revert"; a missing SQL Server database gets a clear message</li>
  </ul>
  <h3>SQL projects (SSDT)</h3>
  <ul>
    <li><code>trek import sqlproj</code> converts classic and SDK-style <code>.sqlproj</code> projects: one change per table, type, schema and other object, in dependency order with <code>[requires]</code> and generated reverts; views, procedures, functions and triggers become CREATE OR ALTER repeatables; the post-deployment script (with <code>:r</code> includes) and SqlCmdVariables come along; foreign-key cycles are split into later changes</li>
    <li><code>trek baseline --from sqlproj</code> adopts databases published from the dacpac without running anything (the post-deployment and permission scripts run once on the next deploy, since the database may have older versions); environments at different versions are adopted oldest first, capturing each one's lead with <code>trek add --from-diff</code></li>
    <li>Every <code>trek baseline</code> on SQL Server records the repeatables whose live definition already matches the script and lists the ones that differ, so the first deploy re-applies only those</li>
  </ul>
</section>

<section class="release" id="v0.3.0">
  <h2>Version 0.3.0 <span class="date">November 2026</span></h2>
  <h3>PostgreSQL</h3>
  <ul>
    <li>A PostgreSQL provider, tested on PostgreSQL 12 through 18: <code>trek init --provider postgresql</code></li>
    <li>Everything SQL Server has: certified plans, revert from stored scripts, environments, variables, bundles, <code>diff-schema</code>, rework, repair and imports</li>
    <li>Statement splitting that understands dollar-quoted bodies; <code>CREATE INDEX CONCURRENTLY</code> and friends run in <code>!notx</code> changes</li>
    <li>Password, Kerberos and Entra ID sign-in (Azure Database for PostgreSQL), TLS modes, SSH tunnels, any Npgsql setting</li>
    <li>A schema fingerprint over PostgreSQL's catalog, from tables, constraints and functions to grants, comments, policies, publications and foreign servers; partitions and privileges can be left out per environment</li>
    <li><code>trek add --from-diff</code> and <code>diff-schema --script</code> generate PostgreSQL DDL: tables, partitions, columns and renames, constraints, indexes, views, functions, triggers, policies, types, sequences, comments and grants, ordered by PostgreSQL's dependency catalog; what PostgreSQL cannot change in place is reported, not guessed</li>
    <li>psql scripts run as they are: <code>\\i</code>/<code>\\ir</code> includes and <code>\\copy … from 'file'</code> become part of the change (hashed, stored, bundled); <code>\\set</code> and <code>:'variables'</code>, <code>\\if</code>, <code>\\echo</code>, <code>COPY … FROM STDIN</code> data and <code>\\gexec</code> work without psql</li>
    <li><code>trek baseline --from sqitch</code> adopts PostgreSQL databases Sqitch deployed, checking its script hashes; imports take <code>--provider postgresql</code></li>
  </ul>
</section>

<section class="release" id="v0.2.0">
  <h2>Version 0.2.0 <span class="date">November 2026</span></h2>
  <h3>Fixing deployed changes</h3>
  <ul>
    <li><code>trek rework</code> adds a change that supersedes a deployed one, with a revert that restores the previous version</li>
    <li><code>trek repair</code> accepts harmless edits to deployed changes, such as a fixed revert script, without running SQL, and re-certifies the journal</li>
    <li><code>trek revert --repeatable</code> puts a view, procedure or function back to its previous definition</li>
  </ul>
  <h3>Build once, deploy everywhere</h3>
  <ul>
    <li><code>trek bundle create</code> packs the plan, scripts and configuration into one byte-reproducible file with SHA-256 hashes</li>
    <li><code>--bundle</code> runs any command from a bundle after checking every hash and the plan head</li>
  </ul>
  <h3>Schema drift</h3>
  <ul>
    <li><code>trek diff-schema</code> lists the objects changed since the last deploy, or the differences between two environments, with line diffs for modules</li>
  </ul>
  <h3>Generating changes</h3>
  <ul>
    <li><code>trek add &lt;name&gt; --from-diff</code> turns schema edits made in your own database into a change: it builds a shadow database from the plan, compares, and writes <code>deploy.sql</code> and <code>revert.sql</code></li>
    <li>Tables, columns, renames, keys, indexes, constraints, views, procedures, functions, triggers, types, sequences, synonyms, temporal tables and partitions; risky edits are reported, not guessed</li>
    <li><code>trek diff-schema --against env --script file</code> writes T-SQL between any two databases</li>
    <li>No extra components: everything comes from SQL Server's catalog views</li>
  </ul>
  <h3>Moving from other tools</h3>
  <ul>
    <li><code>trek import flyway</code> converts versioned, undo and repeatable migrations, placeholders (including Flyway's built-ins), per-script settings and environments from <code>flyway.toml</code> or <code>flyway.conf</code></li>
    <li><code>trek import dbup</code> converts scripts in DbUp's order, <code>$variables$</code> and run-always scripts</li>
    <li><code>trek import grate</code> converts grate and RoundhousE folders in grate's run order, <code>{{{{tokens}}}}</code> and <code>*.ENV.*</code> scripts</li>
    <li><code>trek import sqitch</code> converts Sqitch plans with dependencies, tags and reworked changes</li>
    <li><code>trek baseline --from flyway|dbup|grate|roundhouse</code> adopts a database from the old tool's journal, checking Flyway's checksums and grate's hashes, and records the repeatables it already applied</li>
    <li>Imports mark scripts that cannot run in a transaction <code>!notx</code></li>
  </ul>
  <h3>System-versioned tables and partitions</h3>
  <ul>
    <li>The schema fingerprint records system versioning (period columns, history table, retention) and partitioning (functions, boundaries, schemes, partitioned tables and indexes)</li>
    <li>History tables named by SQL Server fingerprint the same on every server</li>
    <li><code>schemaFingerprint.partitionBoundaries: ignore</code> for partitions maintained by a sliding-window job</li>
    <li>Lint rule TREK004: system versioning switched off and not back on</li>
    <li>Databases with these features deployed by 0.1 get a warning instead of a drift error until their next deploy</li>
  </ul>
</section>

<section class="release" id="v0.1.0">
  <h2>Version 0.1.0 <span class="date">November 2026</span></h2>
  <p>The first release.</p>
  <h3>Migrations</h3>
  <ul>
    <li>Named changes ordered by <code>trek.plan</code>, with dependencies, tags, <code>!notx</code> and <code>!irreversible</code>; merges cleanly with git's union driver</li>
    <li>Deploy, revert and verify scripts; each change, its verify script and its journal row commit in one transaction</li>
    <li>Revert runs the scripts stored in the database at deploy time; <code>--to</code>, <code>--last</code>, <code>--all</code> and <code>rebase</code></li>
    <li>Repeatable scripts (views, procedures, functions) with dependency ordering, and environment-only scripts</li>
    <li>Baseline an existing database; reviewable SQL script output with <code>deploy --script</code></li>
  </ul>
  <h3>Certification and safety</h3>
  <ul>
    <li>SHA-256 script hashes and a hash chain over the plan; certified status when a database matches the plan exactly</li>
    <li>Schema fingerprint after each run and drift detection with <code>verify</code></li>
    <li>Edited-after-deploy detection, deploy lock for concurrent deployers, dependency or strict ordering</li>
    <li>T-SQL linter: statements that cannot run in a transaction, <code>USE</code>, explicit transactions</li>
  </ul>
  <h3>Environments and connectivity</h3>
  <ul>
    <li>Environments with <code>extends</code>, templates, <code>protected</code>, <code>allowRevert</code> and a database ownership guard</li>
    <li>SQL logins, Windows/Kerberos, and every Microsoft Entra ID flow including MFA with a persistent token cache</li>
    <li>Any SqlClient connection-string setting, strict TLS (TDS 8.0), SSH tunnels with host-key verification</li>
    <li>Always Encrypted column master and column encryption keys per environment, with rotation; Azure Key Vault, Windows stores and custom key store providers</li>
    <li>Script variables: built-ins like <code>{{env}}</code> and <code>{{db}}</code>, nested and per-environment variables, rendered-SQL hashes</li>
  </ul>
  <h3>Platforms</h3>
  <ul>
    <li>Windows, macOS and Linux (x64 and Arm64, glibc and musl), a portable build, and a .NET global tool</li>
  </ul>
</section>
"""
    return Page("releases/", "Badger Trek version history", "What's new in each version of Badger Trek.", body, heading="What's new in Badger Trek")


# ---------------------------------------------------------------- compare

def compare():
    y, n, p = '<span class="yes">Yes</span>', '<span class="no">No</span>', '<span class="part">Partly</span>'
    rows = [
        ("Free down / undo", y, '<span class="no">Paid</span>', n, n, y + " (generated)", p + " (older dacpac)", y, y + " (targeted: Pro)"),
        ("Two developers adding changes at once", y + " (named + union merge)", n + " (same V number)", p, p, p + " (snapshot conflicts)", y, p + " (plan conflicts)", p + " (changelog conflicts)"),
        ("Cryptographic hash of every change", y + " SHA-256", p + " CRC32", n, y, n, n, y + " SHA-1", p + " MD5"),
        ("Certifies the order across machines", y + " hash chain", n, n, n, n, n, y, n),
        ("Same SQL on every machine", y, y, y, y, y, n + " (diff at deploy time)", y, y),
        ("Rollback without the original checkout", y + " (stored in DB)", n, n, n, n, n, n, n),
        ("Explicit dependencies between changes", y, n, n, n, n, "n/a", y, n),
        ("Schema drift detection", y, p + " (paid)", n, n, n, y, n, p + " (Pro)"),
        ("Deploy lock for concurrent pipelines", y, y, n, p, y + " (EF 9+)", n, y, y),
        ("Per-environment config and protection", y, y, n, p, n, p, y, y),
        ("Every Entra ID flow incl. MFA", y, p, p, p, p, p, n, p),
        ("Always Encrypted key provisioning", y, n, n, n, n, p, n, n),
        ("Repeatable scripts (views, procs)", y, y, n, y, n, y, n, y),
        ("No runtime to install", y + " single binary", n + " JVM", "library", ".NET tool", ".NET", "SqlPackage", n + " Perl", n + " JVM"),
    ]
    head = "<tr><th></th><th>Badger Trek</th><th>Flyway</th><th>DbUp</th><th>grate</th><th>EF Core</th><th>SSDT / dacpac</th><th>Sqitch</th><th>Liquibase</th></tr>"
    table = "<table><thead>" + head + "</thead><tbody>" + "".join(
        "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"
    body = f"""
<p>Every tool here is good at something. This is how Badger Trek's design relates to them, for SQL Server, Azure SQL, PostgreSQL, MySQL, MariaDB, Oracle and SQLite. Feature sets change; check each project for its current state.</p>
{table}

<h2>What Badger Trek keeps</h2>
<ul>
  <li><strong>From Flyway:</strong> validate, repair, baseline and repeatable scripts; a simple mental model.</li>
  <li><strong>From Sqitch:</strong> named changes, a plan file, explicit dependencies, deploy/revert/verify triplets and a hash chain.</li>
  <li><strong>From grate:</strong> folders for programmable objects that re-run when they change.</li>
  <li><strong>From DbUp:</strong> an embeddable library, so an app can migrate itself at startup.</li>
  <li><strong>From SSDT:</strong> knowing when the live schema drifted from what was deployed.</li>
</ul>

<h2>What it fixes</h2>
<ul>
  <li><strong>Version collisions.</strong> Changes are named; order lives in a line-based plan merged by git's union driver. <code>trek plan check</code> catches the rare real conflict (two changes with the same name).</li>
  <li><strong>Paid or lossy down.</strong> Revert scripts are written by you, required by default, free, and stored with the deploy.</li>
  <li><strong>Weak checksums.</strong> SHA-256 over normalized content (CRLF and BOM differences do not matter, everything else does) plus a chain over the order.</li>
  <li><strong>Rollback depending on your checkout.</strong> The database holds the revert script it will need.</li>
  <li><strong>Non-deterministic deployments.</strong> The SQL that runs is the SQL you reviewed, and a rendered-SQL hash records exactly what ran in each environment.</li>
  <li><strong>AI assistants guessing at the format.</strong> <code>AGENTS.md</code> and <code>trek ai-guide</code> give Claude, Copilot, Cursor and other assistants the rules, they work through the plain CLI (with <code>--json</code>) or the <code>trek mcp</code> server, and <code>plan check</code> tells them what they got wrong. The MCP server never connects to a database. See <a href="{BASE}/docs/ai/">AI assistants</a>.</li>
  <li><strong>SQL Server as a second-class citizen.</strong> Native T-SQL batch splitting, a T-SQL linter, Entra ID, Always Encrypted, Azure SQL connection settings, TDS 8.0.</li>
</ul>
<p>Coming from another tool? See <a href="{BASE}/docs/baseline/">Existing databases</a> for adopting a database that is already in production.</p>
"""
    return Page("compare/", "Badger Trek compared with Flyway, DbUp, grate, EF, SSDT, Sqitch and Liquibase",
                "How Badger Trek compares with other database migration tools for SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite.", body,
                heading="How it compares", lede="Flyway, DbUp, grate, EF Core migrations, SSDT, Sqitch and Liquibase.", wide=True)


# ---------------------------------------------------------------- examples

def examples():
    sections = []

    def ex(anchor, title, intro, *blocks):
        sections.append((anchor, title, f'<h2 id="{anchor}">{title}</h2>{intro}{"".join(blocks)}'))

    ex("create-table", "Create a table", "<p>The basic shape of every change: deploy, the exact opposite in revert, and a verify script that raises an error if the deploy did not take effect. Verify runs inside the same transaction, so a failing check rolls the change back.</p>",
       sql('''CREATE TABLE dbo.Customer (
    Id int IDENTITY NOT NULL CONSTRAINT PK_Customer PRIMARY KEY,
    Name nvarchar(200) NOT NULL,
    Email nvarchar(320) NULL,
    CreatedAt datetime2(3) NOT NULL CONSTRAINT DF_Customer_CreatedAt DEFAULT (sysutcdatetime())
);

CREATE UNIQUE INDEX UX_Customer_Email ON dbo.Customer (Email) WHERE Email IS NOT NULL;''', "changes/create-customer/deploy.sql"),
       sql('''DROP TABLE dbo.Customer;''', "changes/create-customer/revert.sql"),
       sql('''IF OBJECT_ID(N'dbo.Customer', N'U') IS NULL
    THROW 50000, N'dbo.Customer was not created', 1;
IF INDEXPROPERTY(OBJECT_ID(N'dbo.Customer'), N'UX_Customer_Email', 'IsUnique') <> 1
    THROW 50000, N'UX_Customer_Email is missing or not unique', 1;''', "changes/create-customer/verify.sql"),
       sh('''trek add create-customer --note "customer table"'''))

    ex("every-database", "The same table in every database", f"<p>Most examples on this page are T-SQL for SQL Server, but every pattern (deploy, the exact opposite in revert, a verify script that fails when the change is missing) is the same in every database. Here is the table above in each one's own SQL. Each database's page has more: <a href='{BASE}/docs/postgresql/'>PostgreSQL</a>, <a href='{BASE}/docs/mysql/'>MySQL</a>, <a href='{BASE}/docs/mariadb/'>MariaDB</a>, <a href='{BASE}/docs/oracle/'>Oracle</a>, <a href='{BASE}/docs/sqlite/'>SQLite</a>.</p>",
       "<h3>PostgreSQL</h3>",
       sql('''CREATE TABLE public.customer (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name varchar(200) NOT NULL,
    email varchar(320),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX customer_email_key ON public.customer (email) WHERE email IS NOT NULL;''', "changes/create-customer/deploy.sql"),
       sql('''DROP TABLE public.customer;''', "changes/create-customer/revert.sql"),
       sql('''DO $$
BEGIN
    IF to_regclass('public.customer_email_key') IS NULL THEN
        RAISE EXCEPTION 'customer_email_key is missing';
    END IF;
END $$;''', "changes/create-customer/verify.sql"),
       "<h3>MySQL and MariaDB</h3><p>DDL commits as it runs here, so keep a change to one table and let verify catch a partial deploy.</p>",
       sql('''CREATE TABLE customer (
    id int NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name varchar(200) NOT NULL,
    email varchar(320) NULL,
    created_at datetime(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    UNIQUE KEY ux_customer_email (email)
);''', "changes/create-customer/deploy.sql"),
       sql('''DROP TABLE customer;''', "changes/create-customer/revert.sql"),
       sql('''SELECT id, name, email, created_at FROM customer LIMIT 0;   -- fails if the table or a column is missing''', "changes/create-customer/verify.sql"),
       "<h3>Oracle</h3>",
       sql('''CREATE TABLE customer (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR2(200 CHAR) NOT NULL,
    email VARCHAR2(320 CHAR),
    created_at TIMESTAMP(3) DEFAULT SYSTIMESTAMP NOT NULL
);

CREATE UNIQUE INDEX ux_customer_email ON customer (email);''', "changes/create-customer/deploy.sql"),
       sql('''DROP TABLE customer PURGE;''', "changes/create-customer/revert.sql"),
       sql('''SELECT id, name, email, created_at FROM customer WHERE 1 = 0;''', "changes/create-customer/verify.sql"),
       "<h3>SQLite</h3>",
       sql('''CREATE TABLE customer (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE UNIQUE INDEX customer_email_key ON customer (email) WHERE email IS NOT NULL;''', "changes/create-customer/deploy.sql"),
       sql('''DROP TABLE customer;''', "changes/create-customer/revert.sql"),
       sql('''SELECT id, name, email, created_at FROM customer LIMIT 0;''', "changes/create-customer/verify.sql"))

    ex("add-column", "Add a NOT NULL column to a table with data", "<p>Add it nullable, backfill, then tighten. Batches separated by <code>GO</code> run in order inside the change's transaction. Name constraints explicitly: system-generated names differ between servers.</p>",
       sql('''ALTER TABLE dbo.Customer ADD Status tinyint NULL;
GO
UPDATE dbo.Customer SET Status = 1 WHERE Status IS NULL;
GO
ALTER TABLE dbo.Customer ALTER COLUMN Status tinyint NOT NULL;
ALTER TABLE dbo.Customer ADD CONSTRAINT DF_Customer_Status DEFAULT (1) FOR Status;
ALTER TABLE dbo.Customer ADD CONSTRAINT CK_Customer_Status CHECK (Status IN (1, 2, 3));''', "changes/add-customer-status/deploy.sql"),
       sql('''ALTER TABLE dbo.Customer DROP CONSTRAINT CK_Customer_Status;
ALTER TABLE dbo.Customer DROP CONSTRAINT DF_Customer_Status;
ALTER TABLE dbo.Customer DROP COLUMN Status;''', "changes/add-customer-status/revert.sql"),
       code('''add-customer-status [create-customer] @2026-11-04T09:02Z alice''', "", "trek.plan (line added by trek add -r create-customer)"))

    ex("rename", "Rename a column", "<p>Renames are reversible when you write both directions.</p>",
       sql('''EXEC sp_rename N'dbo.Customer.Email', N'EmailAddress', N'COLUMN';''', "changes/rename-customer-email/deploy.sql"),
       sql('''EXEC sp_rename N'dbo.Customer.EmailAddress', N'Email', N'COLUMN';''', "changes/rename-customer-email/revert.sql"),
       sql('''IF COL_LENGTH(N'dbo.Customer', N'EmailAddress') IS NULL
    THROW 50000, N'EmailAddress column missing', 1;''', "changes/rename-customer-email/verify.sql"))

    ex("data-migration", "Data migration with a reversible split", "<p>Move data into a new shape and keep the revert honest. For very large tables, batch the update.</p>",
       sql('''ALTER TABLE dbo.Customer ADD FirstName nvarchar(100) NULL, LastName nvarchar(100) NULL;
GO
DECLARE @batch int = 5000;
WHILE 1 = 1
BEGIN
    UPDATE TOP (@batch) dbo.Customer
       SET FirstName = LEFT(Name, CHARINDEX(N' ', Name + N' ') - 1),
           LastName  = LTRIM(SUBSTRING(Name, CHARINDEX(N' ', Name + N' ') + 1, 200))
     WHERE FirstName IS NULL;
    IF @@ROWCOUNT < @batch BREAK;
END''', "changes/split-customer-name/deploy.sql"),
       sql('''UPDATE dbo.Customer SET Name = CONCAT_WS(N' ', FirstName, NULLIF(LastName, N''));
ALTER TABLE dbo.Customer DROP COLUMN FirstName, LastName;''', "changes/split-customer-name/revert.sql"))

    ex("irreversible", "An irreversible change", "<p>Some changes cannot be undone, such as dropping data you no longer keep. Mark them <code>!irreversible</code>: no <code>revert.sql</code> is needed and <code>trek revert</code> stops with a clear message instead of guessing. Archiving first is good manners.</p>",
       sql('''SELECT * INTO archive.LegacyOrder_20261103 FROM dbo.LegacyOrder;
DROP TABLE dbo.LegacyOrder;''', "changes/drop-legacy-orders/deploy.sql"),
       sh('''trek add drop-legacy-orders --irreversible'''))

    ex("notx", "Statements that cannot run in a transaction", "<p>Every database refuses some statements inside a transaction: on SQL Server <code>ALTER DATABASE</code>, full-text DDL, <code>RECONFIGURE</code> and resumable index operations; on PostgreSQL <code>CREATE INDEX CONCURRENTLY</code>; on SQLite <code>VACUUM</code>. The linter catches them; mark the change <code>!notx</code> and make the script safe to re-run, because a failure halfway leaves partial work.</p>",
       sql('''IF NOT EXISTS (SELECT 1 FROM sys.fulltext_catalogs WHERE name = N'ftCatalog')
    CREATE FULLTEXT CATALOG ftCatalog;
GO
IF NOT EXISTS (SELECT 1 FROM sys.fulltext_indexes WHERE object_id = OBJECT_ID(N'dbo.Product'))
    CREATE FULLTEXT INDEX ON dbo.Product (Name, Description) KEY INDEX PK_Product ON ftCatalog;''', "changes/product-fulltext/deploy.sql"),
       sql('''IF EXISTS (SELECT 1 FROM sys.fulltext_indexes WHERE object_id = OBJECT_ID(N'dbo.Product'))
    DROP FULLTEXT INDEX ON dbo.Product;
GO
IF EXISTS (SELECT 1 FROM sys.fulltext_catalogs WHERE name = N'ftCatalog')
    DROP FULLTEXT CATALOG ftCatalog;''', "changes/product-fulltext/revert.sql"),
       code('''product-fulltext [create-product] !notx''', "", "trek.plan"))

    ex("temporal", "A system-versioned (temporal) table", "<p>Name the history table so it is the same on every server and the revert can drop it. To change the table later, switch versioning off, change both tables and switch it on again in one change (lint rule TREK004 catches a missing ON).</p>",
       sql('''CREATE TABLE dbo.Price (
    Id int NOT NULL CONSTRAINT PK_Price PRIMARY KEY,
    ProductId int NOT NULL,
    Amount money NOT NULL,
    ValidFrom datetime2 GENERATED ALWAYS AS ROW START HIDDEN NOT NULL,
    ValidTo datetime2 GENERATED ALWAYS AS ROW END HIDDEN NOT NULL,
    PERIOD FOR SYSTEM_TIME (ValidFrom, ValidTo))
WITH (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.PriceHistory, HISTORY_RETENTION_PERIOD = 2 YEARS));''', "changes/create-price/deploy.sql"),
       sql('''ALTER TABLE dbo.Price SET (SYSTEM_VERSIONING = OFF);
DROP TABLE dbo.Price, dbo.PriceHistory;''', "changes/create-price/revert.sql"),
       sql('''IF OBJECTPROPERTY(OBJECT_ID(N'dbo.Price'), 'TableTemporalType') <> 2
    THROW 50000, N'dbo.Price is not system-versioned', 1;''', "changes/create-price/verify.sql"))

    ex("partitions", "A partitioned table", "<p>The function, scheme and table go in one change. Filegroups come from a variable because they differ per environment. If a job adds partitions in production, set <code>schemaFingerprint.partitionBoundaries: ignore</code> for that environment so its splits are not reported as drift.</p>",
       sql('''CREATE PARTITION FUNCTION pfOrderDate (date) AS RANGE RIGHT FOR VALUES ('2026-01-01', '2026-04-01', '2026-07-01', '2026-10-01');
CREATE PARTITION SCHEME psOrderDate AS PARTITION pfOrderDate ALL TO ({OrderFilegroup});
CREATE TABLE dbo.[Order] (
    OrderDate date NOT NULL,
    Id bigint NOT NULL,
    CustomerId int NOT NULL,
    CONSTRAINT PK_Order PRIMARY KEY (OrderDate, Id)) ON psOrderDate (OrderDate);
CREATE INDEX IX_Order_Customer ON dbo.[Order] (CustomerId) ON psOrderDate (OrderDate);''', "changes/create-order/deploy.sql"),
       sql('''DROP TABLE dbo.[Order];
DROP PARTITION SCHEME psOrderDate;
DROP PARTITION FUNCTION pfOrderDate;''', "changes/create-order/revert.sql"),
       yaml('''variables:
  OrderFilegroup: "[PRIMARY]"          # Azure SQL Database has only PRIMARY
environments:
  onprem-prod:
    variables:
      OrderFilegroup: "[FG_Orders]"
    schemaFingerprint:
      partitionBoundaries: ignore      # a job splits new partitions every month''', "trek.yaml"))

    ex("repeatable", "Views, procedures and functions (repeatables)", "<p>Programmable objects live in <code>repeatable/</code> and are written to run again over the previous definition: <code>CREATE OR ALTER</code> on SQL Server (below), <code>CREATE OR REPLACE</code> on PostgreSQL, MariaDB and Oracle, <code>DROP ... IF EXISTS</code> then <code>CREATE</code> on MySQL and SQLite. Badger Trek re-applies one only when its hash changes, after all changes, in dependency order. Declare dependencies with a header.</p>",
       sql('''CREATE OR ALTER VIEW dbo.vActiveCustomer
AS
SELECT Id, Name, EmailAddress
FROM dbo.Customer
WHERE Status = 1;''', "repeatable/views/vActiveCustomer.sql"),
       sql('''-- trek:requires views/vActiveCustomer.sql
CREATE OR ALTER PROCEDURE dbo.usp_FindCustomer
    @search nvarchar(200)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT TOP (50) Id, Name, EmailAddress
    FROM dbo.vActiveCustomer
    WHERE Name LIKE @search + N'%'
    ORDER BY Name;
END''', "repeatable/procedures/usp_FindCustomer.sql"))

    ex("seed", "Seed data for one environment", "<p>Scripts under <code>environments/&lt;name&gt;/</code> run only in that environment, after the shared repeatables. Write them idempotently; they re-run when they change.</p>",
       sql('''-- trek:requires views/vActiveCustomer.sql
MERGE dbo.Customer AS t
USING (VALUES
    (N'Ada Lovelace', N'ada@example.com', 1),
    (N'Grace Hopper', N'grace@example.com', 1)
) AS s (Name, EmailAddress, Status)
    ON t.EmailAddress = s.EmailAddress
WHEN NOT MATCHED THEN
    INSERT (Name, EmailAddress, Status) VALUES (s.Name, s.EmailAddress, s.Status);''', "environments/dev/seed-customers.sql"))

    ex("variables", "Environment-specific names with variables", "<p>The same script targets <code>calc_test</code> in test and <code>calc_prod</code> in prod. Built-ins like <code>{env}</code> and <code>{db}</code> are always available; your own variables live in <code>trek.yaml</code>.</p>",
       yaml('''variables:
  schemas:
    calc: calc_{env}
  AppRole: app_reader
environments:
  test:
    database: AppTest
  prod:
    database: AppProd
    variables:
      AppRole: app_reader_prod
      linkedServer: REPORTING01''', "trek.yaml"),
       sql('''CREATE SCHEMA [{schemas.calc}];
GO
CREATE TABLE [{schemas.calc}].[table1] (
    Id int NOT NULL PRIMARY KEY,
    Note nvarchar(100) NOT NULL DEFAULT (N'{{env}} stays literal')
);
GO
CREATE ROLE [{AppRole}];
GRANT SELECT ON SCHEMA::[{schemas.calc}] TO [{AppRole}];
PRINT 'deployed {change} to {env} ({db}) with trek {trek.version}';''', "changes/create-calc-schema/deploy.sql"),
       sh('''trek render create-calc-schema -e prod    # prints the exact SQL prod will receive
trek vars -e prod                          # every variable, its value and where it came from'''),
       sql('''CREATE SCHEMA [calc_prod];
GO
CREATE TABLE [calc_prod].[table1] (
    Id int NOT NULL PRIMARY KEY,
    Note nvarchar(100) NOT NULL DEFAULT (N'{env} stays literal')
);
GO
CREATE ROLE [app_reader_prod];
GRANT SELECT ON SCHEMA::[calc_prod] TO [app_reader_prod];
PRINT 'deployed create-calc-schema to prod (AppProd) with trek 0.1.0';''', "output of trek render -e prod"))

    ex("security", "Logins, users and grants that differ per environment", "<p>Principals usually differ per environment. Keep the shape in the change and the names in variables. Secrets come from the environment, never from the file.</p>",
       yaml('''environments:
  prod:
    variables:
      apiIdentity: myapp-api-prod          # Entra managed identity name
  test:
    variables:
      apiIdentity: myapp-api-test''', "trek.yaml"),
       sql('''CREATE USER [{apiIdentity}] FROM EXTERNAL PROVIDER;
ALTER ROLE db_datareader ADD MEMBER [{apiIdentity}];
GRANT EXECUTE ON SCHEMA::dbo TO [{apiIdentity}];''', "changes/grant-api-identity/deploy.sql"),
       sql('''REVOKE EXECUTE ON SCHEMA::dbo FROM [{apiIdentity}];
ALTER ROLE db_datareader DROP MEMBER [{apiIdentity}];
DROP USER [{apiIdentity}];''', "changes/grant-api-identity/revert.sql"))

    ex("always-encrypted", "An Always Encrypted column", "<p>The change names a column encryption key; each environment decides which column master key protects it. Badger Trek creates the keys before the change runs.</p>",
       yaml('''environments:
  test:
    alwaysEncrypted:
      columnMasterKeys:
        CMK_Test: { keyStore: AZURE_KEY_VAULT, keyPath: "https://myapp-test-kv.vault.azure.net/keys/cmk/1a2b3c" }
      columnEncryptionKeys:
        CEK_Customer: { columnMasterKey: CMK_Test }
  prod:
    alwaysEncrypted:
      columnMasterKeys:
        CMK_Prod_2026: { keyStore: AZURE_KEY_VAULT, keyPath: "https://myapp-prod-kv.vault.azure.net/keys/cmk/9f8e7d" }
      columnEncryptionKeys:
        CEK_Customer: { columnMasterKey: CMK_Prod_2026 }''', "trek.yaml"),
       sql('''ALTER TABLE dbo.Customer ADD TaxId char(11) COLLATE Latin1_General_BIN2
    ENCRYPTED WITH (
        COLUMN_ENCRYPTION_KEY = CEK_Customer,
        ENCRYPTION_TYPE = Deterministic,
        ALGORITHM = 'AEAD_AES_256_CBC_HMAC_SHA_256') NULL;''', "changes/add-customer-taxid/deploy.sql"),
       sql('''ALTER TABLE dbo.Customer DROP COLUMN TaxId;''', "changes/add-customer-taxid/revert.sql"),
       sh('''trek env status -e prod      # keys: in sync, to create, to rotate, conflicting
trek deploy -e prod           # creates CMK_Prod_2026 and CEK_Customer, then runs the change'''))

    ex("config", "A complete trek.yaml", "<p>A realistic configuration: a local container, Azure test and production, a template for shared settings, and production rules.</p>",
       yaml('''provider: sqlserver
defaultEnvironment: local

preprocessor:
  unknown: error                    # unknown {name} in a script is an error

variables:
  AppRole: app_reader
  schemas:
    reporting: reporting_{env}

environments:
  _azure:                           # template: shared by test and prod through extends
    database: App
    tls: { mode: strict }
    authentication: entraInteractive
    entra:
      tenantId: 7f3c1e2a-0000-0000-0000-000000000000
    connectionProperties:
      Connect Retry Count: 3
      Connect Retry Interval: 10

  local:
    host: localhost
    database: App
    authentication: password
    user: sa
    password: ${env:TREK_LOCAL_PASSWORD}
    tls: { mode: mandatory, trustServerCertificate: true }

  test:
    extends: _azure
    description: Shared test database
    host: myapp-test.database.windows.net

  prod:
    extends: _azure
    description: Production
    host: myapp-prod.database.windows.net
    protected: true                 # type "prod" (or pass --yes) to deploy
    allowRevert: false              # fix forward
    ordering: strict                # exact plan order only
    authentication: entraWorkloadIdentity
    variables:
      AppRole: app_reader_prod
    connectionProperties:
      Command Timeout: 600''', "trek.yaml"))

    ex("plan", "A plan after two developers merged", "<p>Alice and Bob each appended a line on their branches. Git's union merge driver (set up by <code>trek init</code>) kept both lines without a conflict.</p>",
       code('''# Badger Trek plan: one change per line, in deploy order.

create-customer                                  @2026-11-03T14:10Z brock  # customer table
add-customer-status [create-customer]            @2026-11-03T16:42Z brock
@release-1.0
rename-customer-email [create-customer]          @2026-11-04T09:02Z alice
add-order-table [create-customer]                @2026-11-04T09:15Z bob
product-fulltext [create-product] !notx          @2026-11-05T11:30Z bob
drop-legacy-orders !irreversible                 @2026-11-06T08:00Z alice''', "", "trek.plan"),
       sh('''trek plan check     # unique names, dependencies, folders, lint, variables in every environment'''))

    ex("github-actions", "GitHub Actions", "<p>Check on every pull request; deploy to test on merge; deploy to production with workload identity federation (no secrets).</p>",
       yaml('''name: database
on:
  pull_request:
  push:
    branches: [main]

permissions:
  id-token: write      # Entra workload identity federation
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with: { dotnet-version: 10.0.x }
      - run: dotnet tool install --global Badger.Trek
      - run: trek plan check -C db

  deploy:
    if: github.ref == 'refs/heads/main'
    needs: check
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-dotnet@v4
        with: { dotnet-version: 10.0.x }
      - run: dotnet tool install --global Badger.Trek
      - uses: azure/login@v2
        with:
          client-id: ${{ vars.AZURE_CLIENT_ID }}
          tenant-id: ${{ vars.AZURE_TENANT_ID }}
          allow-no-subscriptions: true
      - run: trek deploy -C db -e test --json
      - run: trek deploy -C db -e prod --yes --json
      - run: trek verify -C db -e prod''', ".github/workflows/database.yml"),
       yaml('''  prod:
    extends: _azure
    authentication: entraAzureCli      # uses the azure/login session above''', "trek.yaml (prod for this pipeline)"))

    ex("azure-pipelines", "Azure Pipelines", "<p>With a workload-identity service connection, use <code>entraAzurePipelines</code>, or run inside an AzureCLI task with <code>entraAzureCli</code>.</p>",
       yaml('''steps:
  - task: UseDotNet@2
    inputs: { packageType: sdk, version: 10.0.x }
  - script: dotnet tool install --global Badger.Trek
  - script: trek deploy -C db -e prod --yes
    env:
      SYSTEM_ACCESSTOKEN: $(System.AccessToken)''', "azure-pipelines.yml"),
       yaml('''  prod:
    extends: _azure
    authentication: entraAzurePipelines
    entra:
      tenantId: 7f3c1e2a-0000-0000-0000-000000000000
      clientId: 0a1b2c3d-0000-0000-0000-000000000000
      serviceConnectionId: 5e6f7a8b-0000-0000-0000-000000000000
      systemAccessToken: ${env:SYSTEM_ACCESSTOKEN}''', "trek.yaml"))

    toc = '<div class="toc"><strong>Examples</strong><ul>' + "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t, _ in sections) + "</ul></div>"
    body = toc + "".join(s for _, _, s in sections) + f'<p>A runnable sample project is in the repository under <a href="https://github.com/lonebadger-tech/badger-trek/tree/main/samples/demo-db">samples/demo-db</a>. For every option, see the <a href="{BASE}/docs/">documentation</a>.</p>'
    return Page("examples/", "Badger Trek examples", "Example migration scripts for SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite, plans and configuration for Badger Trek.", body,
                heading="Examples", lede="Copy-ready scripts for common changes, in SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite, plus configuration and CI pipelines.", wide=True)
