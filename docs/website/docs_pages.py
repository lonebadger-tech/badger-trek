"""The documentation section: /badger-trek/docs/..."""
from build import BASE, REPO, VERSION, Page, code, markdown, sh, sql, yaml

SIDEBAR = [
    ("Get started", [
        ("Overview", "docs/"),
        ("Install", "docs/install/"),
        ("Quick start", "docs/quick-start/"),
        ("Project layout", "docs/project/"),
        ("AI assistants", "docs/ai/"),
    ]),
    ("Concepts", [
        ("The plan", "docs/plan/"),
        ("Changes and scripts", "docs/changes/"),
        ("Generating changes", "docs/generating/"),
        ("Hash certification", "docs/certification/"),
        ("Revert (down)", "docs/revert/"),
        ("Fixing deployed changes", "docs/fixing-changes/"),
        ("Teams and ordering", "docs/teamwork/"),
        ("Repeatables", "docs/repeatables/"),
    ]),
    ("Databases", [
        ("SQL Server and Azure SQL", "docs/sqlserver/"),
        ("PostgreSQL", "docs/postgresql/"),
        ("MySQL", "docs/mysql/"),
        ("MariaDB", "docs/mariadb/"),
        ("Oracle", "docs/oracle/"),
        ("SQLite", "docs/sqlite/"),
        ("SQL Server: Always Encrypted", "docs/always-encrypted/"),
        ("SQL Server: temporal tables and partitions", "docs/temporal-partitions/"),
    ]),
    ("Configure", [
        ("Environments", "docs/environments/"),
        ("Authentication", "docs/authentication/"),
        ("Connection settings", "docs/connections/"),
        ("Variables", "docs/variables/"),
    ]),
    ("Operate", [
        ("Command reference", "docs/commands/"),
        ("CI/CD", "docs/ci-cd/"),
        ("Bundles", "docs/bundles/"),
        ("Schema drift", "docs/drift/"),
        ("Existing databases", "docs/baseline/"),
        ("Moving from other tools", "docs/importing/"),
        ("Upgrading from Badger SQL Migrate", "docs/upgrading/"),
        ("Converting between databases", "docs/converting/"),
        ("Journal tables", "docs/journal/"),
        ("Troubleshooting", "docs/troubleshooting/"),
    ]),
    ("Extend", [
        ("Library and providers", "docs/extending/"),
    ]),
]


def doc(path, title, lede, body, description=None):
    return Page(path, f"{title} · Badger Trek", description or lede, body, sidebar=SIDEBAR, heading=title, lede=lede)


def link(path, label):
    return f'<a href="{BASE}/{path}">{label}</a>'


def pages():
    return [overview(), install(), quick_start(), project(), ai(), plan(), changes(), certification(), revert(), fixing_changes(), generating(),
            teamwork(), repeatables(), temporal_partitions(), environments(), authentication(), connections(), variables(), always_encrypted(), sqlserver(), postgresql(), mysql(), mariadb(), oracle(), sqlite(),
            commands(), ci_cd(), bundles(), drift(), baseline(), importing(), upgrading(), converting(), journal(), troubleshooting(), extending()]


# ---------------------------------------------------------------- get started

def overview():
    return doc("docs/", "Documentation", "Everything about Badger Trek, from the first change to production pipelines.", f"""
<p>Badger Trek deploys hand-written SQL changes to SQL Server, Azure SQL, PostgreSQL, MySQL, MariaDB, Oracle and SQLite, in an order you control, and proves afterwards that every database received exactly what you intended. It is a single command-line tool, <code>trek</code>, for Windows, macOS and Linux, and it is built to be used by AI assistants as well as people: an <code>AGENTS.md</code> in every project, a guide for each SQL dialect, <code>--json</code> output and an optional MCP server let Claude, Copilot, Cursor and others write changes trek can certify, through the CLI or MCP. {link("docs/ai/", "AI assistants")}</p>

<h2>Five ideas</h2>
<ol>
  <li><strong>Changes have names.</strong> A change is a folder (<code>changes/add-customer-email/</code>) with a <code>deploy.sql</code>, a <code>revert.sql</code> and an optional <code>verify.sql</code>. No version numbers to collide.</li>
  <li><strong>The plan decides the order.</strong> <code>trek.plan</code> lists changes one per line. Git merges it without conflicts. {link("docs/plan/", "The plan")}</li>
  <li><strong>Everything is hashed.</strong> Each change has a SHA-256 hash, and each position in the plan a chain hash over everything before it. Identical head hash, identical history. {link("docs/certification/", "Hash certification")}</li>
  <li><strong>Down is real.</strong> The database stores the revert script at deploy time and uses it to roll back. {link("docs/revert/", "Revert")}</li>
  <li><strong>Environments hold the differences.</strong> Servers, identities, variables and encryption keys differ per environment; change scripts do not. There is no fixed set: define as many environments as your pipeline has and name them as your team does (dev, integration, qa, uat, staging, preprod, prod or anything else). Protection and fix-forward come from each environment's settings, not its name. {link("docs/environments/#names", "Environments")}</li>
</ol>

<h2 id="ai">Designed with AI in mind</h2>
<p>trek was designed for a world where much of the SQL in a repository is drafted by an AI assistant and reviewed by a person. The same choices that make it safe for a team make it safe for an assistant:</p>
<ul>
  <li><strong>Everything is plain text in the repository.</strong> A change is a folder of <code>.sql</code> files and the order is a line in <code>trek.plan</code>. An assistant reads and writes them like any other code: no hidden state, no generated model, no binary project file.</li>
  <li><strong>Names, not version numbers.</strong> Two assistants (or an assistant and a colleague) working on separate branches can't both pick <code>V12</code>. Named changes and a plan that git merges line by line mean parallel work doesn't collide.</li>
  <li><strong>Every change can be undone and checked.</strong> A change has a revert script, required by default, and an optional verify script that fails when the change didn't take effect. What an assistant writes can be rolled back from the scripts stored in the database, even after its branch is gone.</li>
  <li><strong>Mistakes are caught before a database is involved.</strong> <code>trek plan check</code> needs no connection: it lints each SQL dialect and reports missing reverts, undefined variables and plan errors, and every lint finding with its code, file and line. With <code>--json</code> the assistant gets that as data and fixes its own work.</li>
  <li><strong>History can't be quietly rewritten.</strong> Every deployed change is certified by SHA-256 and a hash chain over the plan, so an assistant that edits a change that has already been deployed is flagged as <em>edited after deploy</em>, instead of slipping through.</li>
  <li><strong>The rules travel with the project.</strong> <code>trek init</code> writes an <code>AGENTS.md</code> for the project's database, <code>trek ai-guide</code> prints the full guide for the installed version, and every page of this site is also Markdown, listed in <a href="/llms.txt">llms.txt</a>.</li>
  <li><strong>Built for tools, not only terminals.</strong> <code>--json</code> output on stdout, messages on stderr and exit codes for scripted checks; commands that would need confirmation fail with a clear message in non-interactive runs instead of waiting for input; a misspelled setting in <code>trek.yaml</code> is an error, not a silent default.</li>
  <li><strong>CLI or MCP, your choice.</strong> Assistants that run commands use the CLI as it is. <code>trek mcp</code> offers the same work as tools for clients that prefer them, and it never connects to a database.</li>
  <li><strong>People stay in charge of databases.</strong> Protected environments make you type the environment's name (or pass <code>--yes</code>) before a deploy, environments like production can refuse reverts, and <code>AGENTS.md</code> tells assistants not to deploy or revert unless asked.</li>
</ul>
<p>{link("docs/ai/", "AI assistants")} shows how to set up Claude Code, Cursor, VS Code and others.</p>

<h2>Where to start</h2>
<ul>
  <li>New project: {link("docs/install/", "Install")}, then the {link("docs/quick-start/", "Quick start")}.</li>
  <li>Database already in production: {link("docs/baseline/", "Existing databases")}.</li>
  <li>Setting up a pipeline: {link("docs/ci-cd/", "CI/CD")} and {link("docs/authentication/", "Authentication")}.</li>
  <li>Working with an AI assistant: {link("docs/ai/", "AI assistants")} (<code>AGENTS.md</code>, the guide, and the CLI or the <code>trek mcp</code> server).</li>
  <li>Looking for a script pattern: {link("examples/", "Examples")}.</li>
</ul>

<h2>Supported databases</h2>
<p>Every feature on these pages (the plan, hash certification, revert, environments, variables, repeatables, bundles, drift detection, generated changes, imports and the AI tooling) works on every database below; what differs, such as how scripts are split and whether DDL can be rolled back, is on each database's page. {link("docs/sqlserver/", "SQL Server and Azure SQL")} · {link("docs/postgresql/", "PostgreSQL")} · {link("docs/mysql/", "MySQL")} · {link("docs/mariadb/", "MariaDB")} · {link("docs/oracle/", "Oracle")} · {link("docs/sqlite/", "SQLite")}</p>
<p>SQL Server 2019 and later (on Windows, Linux and containers, LocalDB included), Azure SQL Database and Azure SQL Managed Instance. PostgreSQL 15 and later. MySQL 8.4 and 9.7 and MariaDB 10.11, 11.4, 11.8 and 12.3 (the LTS releases; see {link("docs/mysql/", "MySQL")} and {link("docs/mariadb/", "MariaDB")}). Oracle Database 19c and 26ai ({link("docs/oracle/", "Oracle")}). SQLite 3.26 and later: trek runs the engine built into it, and the scripts it generates also run on the older SQLite that other programs open your database with ({link("docs/sqlite/#versions", "SQLite versions")}). The engine is vendor-neutral, so other databases can be added as providers ({link("docs/extending/", "Library and providers")}).</p>
""")


def install():
    return doc("docs/install/", "Install", "A .NET tool, or a single executable for your platform.", f"""
<h2>.NET tool</h2>
{sh('''dotnet tool install --global Badger.Trek
trek --version''')}
<p>Requires the .NET 10 SDK. Pin a version per repository with a local tool manifest (<code>dotnet new tool-manifest</code>, then <code>dotnet tool install Badger.Trek</code>) and run it as <code>dotnet trek</code>. (Pass options after the command: <code>dotnet trek add --help</code>. <code>dotnet tool run trek add --help</code> shows dotnet's own help instead.) <code>dotnet trek</code> is found only in the folder that holds <code>.config/dotnet-tools.json</code> and the folders below it: elsewhere dotnet says <em>"dotnet-trek does not exist"</em>. Create the manifest at the repository root, or run <code>dotnet trek</code> from below the folder that has it.</p>

<h2>Standalone executable</h2>
<p>{link("download/", "Download")} the archive for your platform and put <code>trek</code> on your <code>PATH</code>. The executables are self-contained: no .NET runtime needed. Builds exist for Windows (x64, Arm64), macOS (Apple silicon, Intel) and Linux (x64, Arm64, Alpine x64), plus a portable build for any OS with the .NET 10 runtime.</p>

<h2>Check it works</h2>
{sh('''trek --help
trek doctor -C path/to/project -e dev     # configuration, sign-in, connection, journal''')}

<p>One install covers every database: the drivers for SQL Server, PostgreSQL, MySQL, MariaDB and Oracle and the SQLite engine are built in. There are no client tools to install (no sqlcmd, psql, mysql client or SQL*Plus).</p>

<h2>Platform notes</h2>
<ul>
  <li><strong>macOS:</strong> binaries are signed ad hoc but not notarized; clear the quarantine flag once with <code>xattr -d com.apple.quarantine trek</code>.</li>
  <li><strong>Linux:</strong> Kerberos (integrated) sign-in to SQL Server or PostgreSQL needs the system GSSAPI library. Entra interactive sign-in caches tokens with libsecret; without it, use device code or set <code>entra.allowUnencryptedTokenCache</code>. On systems older than glibc 2.33 trek uses the system's SQLite ({link("docs/sqlite/#versions", "SQLite versions")}).</li>
  <li><strong>Windows:</strong> Windows authentication to SQL Server uses SSPI; the Windows certificate store, CNG and CSP key stores for Always Encrypted are available.</li>
</ul>
""")


def quick_start():
    return doc("docs/quick-start/", "Quick start", "From an empty folder to a certified database in ten minutes.", f"""
<p>Pick a database. SQLite needs nothing at all: trek has the engine built in and the database is a file. For SQL Server, PostgreSQL, MySQL, MariaDB or Oracle, a local container works. Set the password first: the <code>local</code> environment that <code>trek init</code> writes reads it from <code>TREK_LOCAL_PASSWORD</code>.</p>
{sh('''export TREK_LOCAL_PASSWORD="Your_str0ng_password"

# one of these (SQLite needs none)
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD="$TREK_LOCAL_PASSWORD" -e POSTGRES_DB=mydatabase postgres:18
docker run -d -p 3306:3306 -e MYSQL_ROOT_PASSWORD="$TREK_LOCAL_PASSWORD" -e MYSQL_DATABASE=mydatabase mysql:8.4
docker run -d -p 3306:3306 -e MARIADB_ROOT_PASSWORD="$TREK_LOCAL_PASSWORD" -e MARIADB_DATABASE=mydatabase mariadb:11.8
docker run -d -p 1521:1521 -e ORACLE_PASSWORD="$TREK_LOCAL_PASSWORD" -e APP_USER=myapp -e APP_USER_PASSWORD="$TREK_LOCAL_PASSWORD" gvenzl/oracle-free:23-slim-faststart
docker run -d -p 1433:1433 -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD="$TREK_LOCAL_PASSWORD" mcr.microsoft.com/mssql/server:2025-latest
#   SQL Server: then create the database, e.g. CREATE DATABASE MyDatabase in SSMS or sqlcmd''')}

<h2>1. Create a project</h2>
{sh('''trek init -C db --provider postgresql    # or sqlserver, mysql, mariadb, oracle, sqlite
cd db''')}
<p>This writes <code>trek.yaml</code> with a <code>local</code> environment for that database, an empty <code>trek.plan</code>, the <code>changes/</code>, <code>repeatable/</code> and <code>environments/</code> folders, an <code>AGENTS.md</code> for AI assistants, and a <code>.gitattributes</code> rule that lets git merge the plan. Check that the <code>local</code> environment in <code>trek.yaml</code> names your database.</p>

<h2>2. Add a change</h2>
{sh('''trek add create-customer''')}
<p>This SQL runs as it is on all six databases. Real projects use each database's own SQL; the {link("examples/", "Examples")} and each database's page show it.</p>
{sql('''CREATE TABLE customer (
    id integer NOT NULL PRIMARY KEY,
    name varchar(200) NOT NULL
);''', "changes/create-customer/deploy.sql")}
{sql('''DROP TABLE customer;''', "changes/create-customer/revert.sql")}
{sql('''SELECT id, name FROM customer WHERE 1 = 0;   -- fails if the table is missing''', "changes/create-customer/verify.sql")}

<h2>3. Check, then deploy</h2>
{sh('''trek plan check          # no database needed: plan, folders, lint, variables
trek doctor              # can we sign in and connect?
trek deploy --dry-run
trek deploy''')}

<h2>4. Look at the result</h2>
{sh('''trek status''')}
{code('''environment    local
target         postgresql://localhost:5432/mydatabase
  + create-customer                          2026-11-03 18:03Z you

database head  0e21ef9c72f3
plan head      0e21ef9c72f3
up to date and certified: database history is identical to the plan.''')}

<h2>5. Change your mind</h2>
{sh('''trek add add-customer-email --requires create-customer
# write deploy.sql / revert.sql
trek deploy
trek revert --last 1        # runs the revert.sql stored at deploy time
trek deploy                 # and forward again
trek log                    # who did what, when, from where''')}

<h2>Next</h2>
<ul>
  <li>Add the rest of your environments, as many as you have and named as you like (qa, staging, preprod, prod ...): {link("docs/environments/", "Environments")}.</li>
  <li>Sign in with Entra ID: {link("docs/authentication/", "Authentication")}.</li>
  <li>Commit <code>db/</code> to git and add <code>trek plan check</code> to CI: {link("docs/ci-cd/", "CI/CD")}.</li>
</ul>
""")


def project():
    return doc("docs/project/", "Project layout", "Files trek reads, and what each is for.", f"""
{code('''db/
  trek.yaml                   provider, environments, variables, preprocessor settings
  trek.plan                   ordered list of changes and tags
  .gitattributes                trek.plan merge=union, *.sql text eol=lf
  changes/
    <change-name>/
      deploy.sql                required
      revert.sql                required unless the change is !irreversible
      verify.sql                optional
  repeatable/                   re-applied when their hash changes (any folder depth)
    views/vActiveCustomer.sql
    procedures/usp_FindCustomer.sql
  environments/
    <environment>/              repeatable scripts for one environment only
      seed.sql''')}
<p>Environments are whatever <code>trek.yaml</code> defines, with any names: <code>environments/qa/</code>, <code>environments/staging/</code> and so on exist only for the environments that need scripts of their own.</p>
<p>Pass the project folder with <code>-C</code> / <code>--project</code> (default: the current folder).</p>

<h2>Rules trek checks</h2>
<ul>
  <li>Every change in the plan has a folder with <code>deploy.sql</code>, and every folder in <code>changes/</code> is in the plan.</li>
  <li>Change names use letters, digits, <code>-</code>, <code>_</code> and <code>.</code>, starting with a letter or digit. Names are case-sensitive.</li>
  <li>A missing <code>revert.sql</code> is an error unless the plan marks the change <code>!irreversible</code>.</li>
  <li>Scripts are read as UTF-8. A byte-order mark and Windows line endings are ignored for hashing.</li>
</ul>
<p><code>trek plan check</code> reports all of these without a database. Put it in a pre-commit hook and in CI.</p>
""")


# ---------------------------------------------------------------- concepts

def ai():
    with open(f"{REPO}/docs/ai-guide.md", encoding="utf-8") as f:
        guide = markdown(f.read())
    return doc("docs/ai/", "AI assistants", "Let Claude, Copilot, Cursor and other AI tools write changes that trek can certify.", f"""
<p>AI coding assistants write good SQL, but they don't know trek's rules: named changes in the plan, a revert for every deploy, one transaction per change, and never editing what has been deployed. trek gives them those rules three ways. Use any or all of them.</p>

<h2 id="cli-or-mcp">CLI or MCP: your choice</h2>
<p>Assistants don't need MCP to use trek. Anything that can run shell commands (Claude Code, Codex, Cursor, Copilot's agent mode) works with the plain CLI, and many people prefer it: there is no server to register, every command shows up in the session where you can read it, and the same commands work in your terminal and in CI. The project's <code>AGENTS.md</code> already tells the assistant which ones to run.</p>
<table>
<tr><th>The assistant wants to</th><th>CLI</th><th>MCP tool</th></tr>
<tr><td>Learn the rules</td><td><code>trek ai-guide</code></td><td><code>guide</code></td></tr>
<tr><td>Add a change with its scripts</td><td><code>trek add &lt;name&gt; --requires &lt;change&gt; --json</code></td><td><code>add_change</code></td></tr>
<tr><td>Supersede a deployed change</td><td><code>trek rework &lt;change&gt; --json</code></td><td><code>rework_change</code></td></tr>
<tr><td>See the plan</td><td><code>trek plan show --json</code></td><td><code>plan_show</code></td></tr>
<tr><td>Check its work</td><td><code>trek plan check --json</code></td><td><code>check</code></td></tr>
<tr><td>See the SQL an environment gets</td><td><code>trek render &lt;change&gt; -e &lt;env&gt;</code></td><td><code>render</code></td></tr>
</table>
<p><code>--json</code> prints machine-readable output on stdout (lint findings with their code, file and line), warnings and errors go to stderr, and exit code 0 means success. With the CLI the assistant edits the <code>.sql</code> files directly. Pick MCP when your assistant can't run commands (Claude Desktop) or you'd rather it work through tools; <a href="#mcp">setup is below</a>.</p>

<h2 id="agents-md">AGENTS.md in every project</h2>
<p><code>trek init</code> and <code>trek import</code> write an <code>AGENTS.md</code> into the project folder: a short version of the rules, filled in for the project's database. Claude Code, Copilot, Cursor, Codex and most other assistants read <code>AGENTS.md</code> on their own. Pass <code>--no-agents-file</code> to skip it, and keep or edit it like any other file: trek never overwrites one that exists. Older projects can get one by running <code>trek init</code> again in the folder; it only creates files that are missing.</p>

<h2 id="guide">The full guide</h2>
{sh('''trek ai-guide > docs/trek-ai-guide.md   # the guide for the installed version''')}
<p><code>trek ai-guide</code> prints the guide below as Markdown, matching the installed version, for assistants that can't browse. Every page of this site is also available as Markdown (add <code>index.md</code> to its address), and <a href="/llms.txt">llms.txt</a> lists them all.</p>

<h2 id="mcp">The MCP server</h2>
<p><code>trek mcp</code> runs a <a href="https://modelcontextprotocol.io">Model Context Protocol</a> server over stdio for one project folder. Assistants that support MCP then add changes, write scripts and run the checks through tools instead of guessing at file formats and command output:</p>
<table>
<tr><th>Tool</th><th>Does</th></tr>
<tr><td><code>project_info</code></td><td>The database dialect, environments, variable names and plan size</td></tr>
<tr><td><code>plan_show</code>, <code>read_change</code></td><td>The plan, and a change's scripts</td></tr>
<tr><td><code>add_change</code></td><td>Add a change with its deploy, revert and verify scripts in one call, like <code>trek add</code></td></tr>
<tr><td><code>write_change_script</code>, <code>update_change</code></td><td>Edit a change that hasn't been deployed: a script, or its <code>!notx</code>, <code>!irreversible</code>, requires and note</td></tr>
<tr><td><code>rework_change</code></td><td>Supersede a deployed change, like <code>trek rework</code></td></tr>
<tr><td><code>write_repeatable</code></td><td>Create or replace a view, procedure, function or environment script</td></tr>
<tr><td><code>check</code>, <code>lint_sql</code></td><td><code>plan check</code> with each lint finding's code, file and line; lint SQL before writing it</td></tr>
<tr><td><code>render</code></td><td>A script with an environment's variables filled in</td></tr>
<tr><td><code>guide</code></td><td>The guide below (also a resource, <code>trek://guide</code>, and a <code>write-migration</code> prompt)</td></tr>
</table>
<p>The server reads and writes files in the project folder only. It never connects to a database and never needs a password, so an assistant can draft changes but a person deploys them with <code>trek deploy</code>.</p>
<p>Claude Code, from the repository root:</p>
{sh('''claude mcp add trek -- trek mcp -C db''')}
<p>Claude Desktop (<code>claude_desktop_config.json</code>), Cursor (<code>.cursor/mcp.json</code>) and other clients that use the same format:</p>
{code('''{{
  "mcpServers": {{
    "trek": {{ "command": "trek", "args": ["mcp", "-C", "/path/to/repo/db"] }}
  }}
}}''', "json")}
<p>VS Code (<code>.vscode/mcp.json</code>):</p>
{code('''{{
  "servers": {{
    "trek": {{ "type": "stdio", "command": "trek", "args": ["mcp", "-C", "${{workspaceFolder}}/db"] }}
  }}
}}''', "json")}
<p>Installed as a .NET tool, <code>trek</code> is on the path; with the downloaded executable, give its full path as <code>command</code>.</p>

<h2 id="review">Review what the assistant wrote</h2>
<ul>
  <li>Read every <code>revert.sql</code>: it must undo the deploy exactly. Try it locally with <code>trek deploy</code>, <code>trek revert --last 1</code>, <code>trek deploy</code>, then <code>trek verify</code>.</li>
  <li>Run <code>trek plan check</code> in CI so lint errors and undefined variables never merge.</li>
  <li>Check that the assistant didn't edit a change that is already deployed: <code>trek status</code> flags it as <em>edited after deploy</em>.</li>
</ul>

<hr>
{guide}
""")


def plan():
    return doc("docs/plan/", "The plan", "trek.plan is the single source of deploy order.", f"""
{code('''# comments start with #
create-customer                                 @2026-11-03T14:10Z brock  # a note
add-customer-email [create-customer]            @2026-11-04T09:02Z alice
rebuild-fulltext [create-product] !notx         @2026-11-04T09:15Z bob
drop-legacy !irreversible                       @2026-11-05T08:00Z alice
@release-1.4''', "", "trek.plan")}

<h2>Line syntax</h2>
<table>
<tr><th>Part</th><th>Meaning</th></tr>
<tr><td><code>name</code></td><td>The change; matches <code>changes/name/</code>.</td></tr>
<tr><td><code>[a b]</code></td><td>Changes this one requires. They must appear earlier in the plan.</td></tr>
<tr><td><code>!notx</code></td><td>Run outside a transaction (see {link("docs/changes/", "Changes")}).</td></tr>
<tr><td><code>!irreversible</code></td><td>No revert script; revert stops here with an explicit error.</td></tr>
<tr><td><code>@timestamp author</code></td><td>When and by whom it was planned. Informational, not hashed.</td></tr>
<tr><td><code># note</code></td><td>A note. Not hashed.</td></tr>
<tr><td><code>@tag</code> (own line)</td><td>Tags the change above it. Use as <code>--to @tag</code>.</td></tr>
</table>
<p><code>trek add</code> and <code>trek tag</code> write these lines for you. The name, dependencies and flags are part of the change's hash; notes, authors and timestamps are not.</p>

<h2>Why one change per line</h2>
<p>When two developers each append a change on their branches, git's <code>union</code> merge driver keeps both lines instead of reporting a conflict. <code>trek init</code> adds the rule to <code>.gitattributes</code>:</p>
{code('''trek.plan merge=union''', "", ".gitattributes")}
<p>Run <code>trek plan check</code> after merging. It catches the cases a union merge cannot judge: the same name added twice, a dependency on a change that was removed, or a folder without a plan line. See {link("docs/teamwork/", "Teams and ordering")}.</p>

<h2>Targets</h2>
<p><code>--to</code> accepts a change name or a tag: <code>trek deploy --to @release-1.4</code> deploys up to and including the tagged change.</p>
""")


def changes():
    return doc("docs/changes/", "Changes and scripts", "deploy.sql, revert.sql, verify.sql, batches, transactions and the linter.", f"""
<h2>The three scripts</h2>
<table>
<tr><th>Script</th><th>Runs</th><th>Purpose</th></tr>
<tr><td><code>deploy.sql</code></td><td><code>trek deploy</code></td><td>Make the change.</td></tr>
<tr><td><code>revert.sql</code></td><td><code>trek revert</code>, <code>rebase</code></td><td>Undo exactly what deploy did.</td></tr>
<tr><td><code>verify.sql</code></td><td>After deploy, and in <code>trek verify</code></td><td>Raise an error if the change is not in effect.</td></tr>
</table>

<h2>How scripts are split</h2>
<p>trek splits each script the way that database's own command-line client does, so scripts written for those tools run as they are:</p>
<table>
<tr><th>Database</th><th>Splits on</th></tr>
<tr><td>{link("docs/sqlserver/#batches", "SQL Server")}</td><td>Lines holding only <code>GO</code>, as SSMS and sqlcmd do</td></tr>
<tr><td>{link("docs/postgresql/#psql", "PostgreSQL")}</td><td><code>;</code>, as psql does (not inside <code>$$</code> bodies); psql meta-commands such as <code>\\i</code> and <code>\\set</code> work</td></tr>
<tr><td>{link("docs/mysql/#delimiter", "MySQL")} and {link("docs/mariadb/", "MariaDB")}</td><td><code>;</code>, with <code>DELIMITER</code> around stored program bodies, as the <code>mysql</code> client does</td></tr>
<tr><td>{link("docs/oracle/#scripts", "Oracle")}</td><td><code>;</code>, and a line holding only <code>/</code> after a PL/SQL block, as SQL*Plus and SQLcl do</td></tr>
<tr><td>{link("docs/sqlite/", "SQLite")}</td><td><code>;</code>, as the <code>sqlite3</code> shell does (not inside trigger bodies)</td></tr>
</table>

<h2>Transactions</h2>
<p>By default a change runs in one transaction: every statement of <code>deploy.sql</code>, then <code>verify.sql</code>, then the journal row. Any error rolls back all of it and records a <code>fail</code> event; the database is as it was. That holds on SQL Server, PostgreSQL and SQLite, whose DDL is transactional.</p>
<p><strong>MySQL, MariaDB and Oracle</strong> commit DDL as it runs, so there their changes run without a transaction: a change that fails part-way keeps what already ran, and is recorded only when all of it has run. Keep each change small there, use <code>IF [NOT] EXISTS</code> where the database has it, and write a verify script.</p>
<p>Some statements cannot run in a transaction anywhere (<code>CREATE INDEX CONCURRENTLY</code>, <code>ALTER DATABASE</code>, <code>VACUUM</code> ...). Mark those changes <code>!notx</code>: statements then run one after another without a transaction, and the journal row is written only after the last succeeds. Write such scripts so they can be re-run (<code>IF NOT EXISTS</code>), because a failure can leave partial work.</p>

<h2>Linter</h2>
<p>Before anything runs, <code>plan check</code> and <code>deploy</code> lint every script for its database: on SQL Server with Microsoft's T-SQL parser, on the others with checks for that database's rules. Each finding has a code, a file and a line.</p>
<table>
<tr><th>Code</th><th>Databases</th><th>Finding</th></tr>
<tr><td><code>TREK000</code></td><td>SQL Server</td><td>The script did not parse; lint skipped (SQL Server may still accept it).</td></tr>
<tr><td><code>TREK001</code></td><td>All</td><td>A statement cannot run in a transaction and the change is not <code>!notx</code>.</td></tr>
<tr><td><code>TREK002</code></td><td>SQL Server</td><td><code>USE</code>: trek deploys to the environment's database; switching databases inside a script breaks that.</td></tr>
<tr><td><code>TREK003</code></td><td>All</td><td><code>BEGIN</code>, <code>COMMIT</code> or <code>ROLLBACK</code> inside a transactional change: it would end trek's transaction.</td></tr>
<tr><td><code>TREK004</code></td><td>SQL Server</td><td><code>SYSTEM_VERSIONING = OFF</code> for a table that the same script neither turns back on nor drops.</td></tr>
<tr><td><code>TREK005</code></td><td>PostgreSQL, MySQL, MariaDB, Oracle, SQLite</td><td>A client command trek cannot run (psql <code>\\connect</code>, mysql <code>source</code>, SQL*Plus <code>@file</code>, sqlite3 <code>.read</code>), or a stored program body without its <code>DELIMITER</code> or <code>/</code> line.</td></tr>
<tr><td><code>TREK007</code></td><td>PostgreSQL</td><td>An enum value added with <code>ADD VALUE</code> is used in the same change.</td></tr>
<tr><td><code>TREK008</code></td><td>Oracle, SQLite</td><td>SQL newer than <code>oracle.minVersion</code> or <code>sqlite.minVersion</code>.</td></tr>
<tr><td><code>TREK009</code></td><td>MySQL, MariaDB, Oracle</td><td><code>USE</code> or <code>ALTER SESSION SET CURRENT_SCHEMA</code> sends the rest of the change elsewhere.</td></tr>
</table>

<h2>Immutability</h2>
<p>Once a change is deployed anywhere, treat its scripts as frozen. If its hash in your working copy differs from the hash a database recorded, <code>status</code> marks it <em>edited after deploy</em> and <code>deploy</code> refuses to continue. To change behaviour, add a new change. Whitespace counts; only BOMs and line endings are normalized.</p>

<h2>Output</h2>
<p>Messages a script prints (SQL Server's <code>PRINT</code>, PostgreSQL's <code>RAISE NOTICE</code>, Oracle's <code>DBMS_OUTPUT</code> ...) appear with <code>-v</code>.</p>
""")


def certification():
    return doc("docs/certification/", "Hash certification", "How trek proves two databases got identical changes in the same order.", f"""
<h2>Script hash</h2>
<p>Each change's script hash is SHA-256 over its name, dependencies, flags, and the text of deploy, revert and verify, each part length-prefixed so text cannot move between scripts without changing the hash. Before hashing, a UTF-8 byte-order mark is removed and CRLF/CR become LF: a Windows checkout and a macOS checkout of the same commit hash identically. Every other difference, including whitespace, changes the hash.</p>

<h2>Chain id</h2>
<p>Each change also gets a chain id: SHA-256 of the provider, the change name, its script hash and the chain id of the change before it. Like a git commit id, it depends on everything earlier. The chain id of the last change is the <strong>plan head</strong> (<code>trek plan show</code>).</p>
<p>When a database deploys a change, it records a chain id computed from <em>its own</em> deploy order. If the database received a prefix of the plan, in plan order, with identical scripts, its head equals the plan's chain id at that position, and <code>trek status</code> reports it as <strong>certified</strong>. Two databases with the same head received byte-identical history.</p>

<h2>Rendered hash</h2>
<p>Scripts can contain {link("docs/variables/", "variables")} that differ per environment, so the SQL that runs in test and prod is not the same text. Badger Trek therefore stores a second hash per change: SHA-256 of deploy and verify as rendered for that environment, plus one for the rendered revert. That separates "same change" (chain id, equal across environments) from "same SQL executed here" (rendered hash). <code>trek verify</code> reports changes whose variables now render differently; <code>revert</code> refuses to run a revert script that no longer matches.</p>

<h2>Schema fingerprint</h2>
<p>After each run trek records a fingerprint: a hash of a canonical, sorted description of the schema (tables, columns, types, defaults, indexes, keys, constraints, module definitions, types, sequences, synonyms). System-generated constraint names, which differ from server to server, are masked; the <code>trek</code> journal schema is excluded. <code>trek verify</code> compares the live schema with the last fingerprint, so a hotfix made outside trek shows up as drift.</p>

<h2>What status tells you</h2>
<table>
<tr><th>Status</th><th>Meaning</th></tr>
<tr><td>up to date and certified</td><td>Every planned change applied, in plan order, with identical scripts.</td></tr>
<tr><td>applied, not in plan order</td><td>Same changes, different order (out-of-order deploys on a shared database).</td></tr>
<tr><td>edited after deploy</td><td>The working copy's scripts differ from what this database ran.</td></tr>
<tr><td>deployed but not in plan</td><td>An orphan: removed from the plan, or from another branch. It can still be reverted.</td></tr>
</table>
<p>Releases of trek itself publish SHA-256 sums for every download, so the tool can be verified the same way.</p>
""")


def revert():
    return doc("docs/revert/", "Revert (down)", "Rolling back with the scripts the database stored at deploy time.", f"""
{sh('''trek revert --last 1               # the most recently deployed change
trek revert --to create-customer    # everything deployed after it (it stays)
trek revert --to @release-1.4
trek revert --all
trek revert --to x --dry-run        # list, change nothing
trek rebase --to x                  # revert to x, then deploy to the head again
trek revert --repeatable views/vCustomer.sql   # put a view back to its previous definition''')}
<p>Changes are reverted in reverse deploy order, each in its own transaction (unless <code>!notx</code>), with a <code>revert</code> event in the log. Revert asks for confirmation; pass <code>--yes</code> in scripts.</p>

<h2>Stored scripts</h2>
<p>When a change is deployed, its deploy, revert and verify scripts are saved in the journal. Revert runs the <em>saved</em> revert script. You can switch branches, delete the change, or roll back from a machine that never had the code, and the database still knows how to undo itself. If your working copy's revert script differs from the saved one, trek says so and uses the saved one.</p>

<h2>Guards</h2>
<ul>
  <li><code>!irreversible</code> changes stop the revert before anything runs.</li>
  <li>Environments with <code>allowRevert: false</code> refuse revert and rebase. Use it for production and fix forward.</li>
  <li>If a variable used by the revert script changed since deploy, revert refuses (it would undo something other than what was done). Check <code>trek vars</code>; override with <code>--allow-variable-drift</code>.</li>
  <li>Protected environments ask you to type the environment name.</li>
</ul>

<p>A revert script with a bug can be fixed after deploy without breaking certification; see {link("docs/fixing-changes/", "Fixing deployed changes")}. Repeatables are reverted one by one; see {link("docs/repeatables/#revert", "Repeatables")}.</p>

<p>A revert script may drop a view, procedure or function that a repeatable owns, for example a view over the table it drops. The next deploy after a revert runs every repeatable again, so those objects come back; see {link("docs/repeatables/#reapply", "Repeatables")}.</p>

<h2>Writing good revert scripts</h2>
<ul>
  <li>Undo in reverse order of the deploy.</li>
  <li>Drop what you created; restore what you changed. For data changes, keep enough information in the deploy (for example a backup table) to restore it.</li>
  <li>Test the pair: <code>trek rebase --to &lt;previous change&gt;</code> on a dev database runs revert and deploy back to back. <code>trek verify</code> afterwards should match the original fingerprint.</li>
</ul>
""")


def fixing_changes():
    return doc("docs/fixing-changes/", "Fixing deployed changes", "Rework a change that needs to do something new; repair one whose scripts were edited harmlessly.", f"""
<p>A deployed change is immutable: if its scripts change, even by one character, its hash no longer matches the database and deploy stops. That protects every database from running something other than what the others ran. There are two ways forward, depending on what the edit is.</p>

<table>
<tr><th>The edit</th><th>Use</th><th>Runs SQL?</th></tr>
<tr><td>The change must do something different (a new procedure body, another column)</td><td><code>trek rework</code>: a new change that supersedes it</td><td>Yes, as a normal deploy</td></tr>
<tr><td>A bug in <code>revert.sql</code> or <code>verify.sql</code>, a comment, formatting, a new <code>!notx</code> flag</td><td><code>trek repair</code>: accept the edit in the journal</td><td>No</td></tr>
</table>

<h2 id="rework">Rework</h2>
{sh('''trek rework get-customer            # adds get-customer-v2
trek rework get-customer --as get-customer-by-email -n "search by email"''')}
<p>Rework adds a change named <code>&lt;change&gt;-v2</code> (then <code>-v3</code>, and so on) that requires the original:</p>
<ul>
  <li><code>deploy.sql</code> starts as a copy of the original deploy script. Edit it.</li>
  <li><code>revert.sql</code> is the original deploy script, so reverting the rework restores the previous version.</li>
  <li><code>verify.sql</code> is copied when the original has one; <code>!notx</code> carries over.</li>
</ul>
<p>Rework fits definitions that can be run again: <code>CREATE OR ALTER</code> procedures, views and functions kept in changes, permissions, and idempotent data fixes. For a table change, edit both scripts: an <code>ALTER TABLE</code> to deploy and its opposite to revert.</p>
{sql('''-- Revert get-customer-v2: restore what get-customer deployed.
-- Copied from changes/get-customer/deploy.sql; edit it if that script cannot simply be run again.

CREATE OR ALTER PROCEDURE dbo.GetCustomer @Id int AS
SELECT Id, Name FROM dbo.Customer WHERE Id = @Id;''', "changes/get-customer-v2/revert.sql")}
<p>Already edited the original by mistake? Move your edits into the new change and restore the original (<code>git checkout -- changes/get-customer</code>), so it matches what was deployed.</p>

<h2 id="repair">Repair</h2>
{sh('''trek status -e test                      # ! create-order  EDITED AFTER DEPLOY
trek repair create-order -e test --reason "revert dropped the wrong index"
trek repair --all --dry-run -e test     # list every edited change and what differs''')}
<p>Repair records the working copy's scripts, hashes and flags for the named changes and recomputes the chain ids of every change deployed after them, so the database certifies against the plan again. It runs no SQL. Each repaired change gets a <code>repair</code> event in the log with what differed, the old hash and your reason.</p>
<ul>
  <li>Repair is per database: run it in every environment that has the change.</li>
  <li>A fixed <code>revert.sql</code> is what revert will run from then on, because revert uses the scripts stored in the journal.</li>
  <li>When <code>deploy.sql</code> itself differs, trek warns and always asks for confirmation (type the environment name): databases that already ran the old script keep the old result. Only repair deploy edits that change nothing, and put real changes in a rework.</li>
  <li>Repair takes the deploy lock and respects the environment ownership guard.</li>
</ul>
""")


def generating():
    return doc("docs/generating/", "Generating changes", "Make schema edits in your own database with any tool, then let trek write the change.", f"""
{sh('''trek add customer-phone --from-diff                 # compare 'local' with the plan, write the change
trek add customer-phone --from-diff --dry-run       # print the deploy script, write nothing
trek add customer-phone --from-diff --shadow-env docker -n "phone numbers"''')}
<p>Change your development database however you like (SSMS, pgAdmin, MySQL Workbench, SQL Developer, DBeaver, DB Browser for SQLite, a table designer, a script), then run <code>trek add &lt;name&gt; --from-diff</code>. trek:</p>
<ol>
  <li>checks that the database has exactly a prefix of the plan deployed, in order (otherwise the comparison would include unrelated differences);</li>
  <li>creates a temporary <strong>shadow database</strong> on the same server and deploys the plan to it, as far as your database has it, with your environment's variables and keys;</li>
  <li>compares the two catalogs and writes <code>changes/&lt;name&gt;/deploy.sql</code> (shadow → your database) and <code>revert.sql</code> (back again), with a summary and warnings at the top;</li>
  <li>appends the change to <code>trek.plan</code>, marks it <code>!notx</code> if needed, and records it as applied in your database, which already has it (<code>--no-record</code> to skip);</li>
  <li>drops the shadow database (<code>--keep-shadow</code> to look at it).</li>
</ol>
<p>Everything is read from the database's own catalog with the same driver trek already uses (no SqlPackage, pg_dump, mysqldump or Data Pump): nothing else to install, on any OS. It works on all six databases; what each one scripts is below, and on the {link("docs/mysql/#generating", "MySQL")}, {link("docs/mariadb/", "MariaDB")} and {link("docs/oracle/#generating", "Oracle")} pages.</p>
{sql('''-- Deploy customer-phone: generated by Badger Trek from 'local'. Review before committing.
--   + column dbo.Customer.Phone varchar(30)
--   + index dbo.Customer.IX_Customer_Phone

ALTER TABLE [dbo].[Customer] ADD [Phone] varchar(30) NULL;
GO

CREATE NONCLUSTERED INDEX [IX_Customer_Phone] ON [dbo].[Customer] ([Phone]) WHERE ([Phone] IS NOT NULL);
GO''', "changes/customer-phone/deploy.sql")}

<h2>On SQL Server</h2>
<table>
<tr><th>Objects</th><th>Changes</th></tr>
<tr><td>Schemas, tables, columns</td><td>Create and drop; add, drop and alter columns (type, length, nullability, collation, masking); defaults; a column replaced by one with the same definition becomes a rename (<code>sp_rename</code>)</td></tr>
<tr><td>Keys, indexes, constraints</td><td>Primary keys, unique constraints, indexes (filtered, included columns, descending, columnstore, compression, partitioned), foreign keys (actions, NOCHECK), check constraints. Indexes and constraints on a column whose type changes are dropped and re-created around the change.</td></tr>
<tr><td>Views, procedures, functions, triggers</td><td><code>CREATE OR ALTER</code>, in dependency order; dropped in reverse order</td></tr>
<tr><td>Types, sequences, synonyms</td><td>Alias and table types, sequences (increment, limits, cycle, cache), synonyms</td></tr>
<tr><td>System-versioned tables</td><td>New temporal tables with their history table and retention; retention changes</td></tr>
<tr><td>Partitioning</td><td>Partition functions and schemes; boundaries added (<code>SPLIT</code>) and removed (<code>MERGE</code>); tables and indexes on a scheme</td></tr>
</table>
<h2>On PostgreSQL</h2>
<table>
<tr><th>Objects</th><th>Changes</th></tr>
<tr><td>Schemas, tables, columns</td><td>Create and drop (including partitioned tables, partitions, inheritance, unlogged and foreign tables); add, drop and alter columns (type with <code>USING</code>, collation, nullability, defaults, identity and its options, storage); a column replaced by one with the same definition becomes <code>RENAME COLUMN</code>; partitions attached and detached; row-level security, replica identity, storage parameters and tablespaces</td></tr>
<tr><td>Keys, indexes, constraints</td><td>Primary keys, unique, exclusion, check and foreign keys; indexes (partial, expression, included columns, on partitioned tables); statistics objects</td></tr>
<tr><td>Views, functions, triggers</td><td>Views and materialized views (with their indexes), functions, procedures, aggregates, operators, casts, triggers, event triggers, rules and policies, in pg_depend order. A function whose signature stays the same is changed with <code>CREATE OR REPLACE</code>; otherwise it is dropped and created again together with the views, indexes, constraints and triggers that use it.</td></tr>
<tr><td>Types and the rest</td><td>Enums (new values with <code>ADD VALUE</code>), domains (defaults, <code>NOT NULL</code>, constraints), composite types (attributes), range types, sequences, collations, extensions (<code>UPDATE TO</code>), text search configurations and dictionaries, publications, foreign data wrappers, servers and user mappings</td></tr>
<tr><td>Comments and privileges</td><td><code>COMMENT ON</code>, <code>GRANT</code>/<code>REVOKE</code> (tables, columns, sequences, functions, schemas, types) and default privileges, written again for objects the script re-creates</td></tr>
</table>
<p>Views, triggers, policies and rules on a table whose columns are dropped or retyped are dropped first and re-created after, because PostgreSQL refuses the <code>ALTER</code> while they exist. The script starts with <code>SET LOCAL check_function_bodies = off</code> so function bodies may refer to objects created later in it. PostgreSQL-specific warnings: removing or reordering enum values and changing a domain's base type while columns use them, changing how a table is partitioned, changing a generated column's expression, foreign table options, ordered-set aggregates and subscriptions (their connection holds a password).</p>
{sql('''-- Deploy orders: generated by Badger Trek from 'local'. Review before committing.
--   + type public.status
--   + column public.customer.email character varying(200)
--   + table public.orders

CREATE TYPE public.status AS ENUM ('new', 'done');

ALTER TABLE public.customer ADD COLUMN email character varying(200);

CREATE TABLE public.orders (
    id bigint NOT NULL,
    customer_id integer NOT NULL,
    status public.status DEFAULT 'new'::public.status NOT NULL);

ALTER TABLE public.orders ADD CONSTRAINT orders_pkey PRIMARY KEY (id);

ALTER TABLE public.orders ADD CONSTRAINT orders_customer_id_fkey FOREIGN KEY (customer_id) REFERENCES public.customer(id);''', "changes/orders/deploy.sql")}

<p>Constraints SQL Server named itself (<code>DF__Order__Total__3B75D760</code>) have a different name on every server, so the script finds them at deploy time instead of hard-coding a name.</p>

<h2>On SQLite</h2>
<p>SQLite's <code>ALTER TABLE</code> can rename a column, add one and (from SQLite 3.35) drop a simple one, and trek uses it for exactly those; it drops columns in place only when the project's <code>sqlite.minVersion</code> is 3.35 or later, and otherwise rebuilds the table. Every other table change (a type, a constraint, a key, a default, column order) is the rebuild SQLite documents: create the new table under a temporary name, copy the rows by column name (a column at the same position with the same definition and a new name is a rename), drop the old table, rename the new one, and re-create its indexes and triggers. Views and triggers that refer to the table, directly or through other views, are dropped first and re-created after, because SQLite re-checks them when a table is renamed. Indexes, views and triggers are compared as written, ignoring layout and identifier quoting.</p>
<p>When other tables have foreign keys to a rebuilt table, both scripts switch foreign keys off, which SQLite only allows outside a transaction, so the change is <code>!notx</code> and the script runs its own transaction. Before <code>COMMIT</code> it checks every foreign key and stops with <code>CHECK constraint failed: foreign_key_violation</code> if any row no longer matches.</p>
{sql('''PRAGMA foreign_keys = OFF;

BEGIN;

DROP VIEW v_customer;

CREATE TABLE trek_new_customer (id INTEGER PRIMARY KEY, full_name TEXT NOT NULL, email TEXT COLLATE NOCASE);

INSERT INTO trek_new_customer (id, full_name, email)
SELECT id, name, email FROM customer;

DROP TABLE customer;

ALTER TABLE trek_new_customer RENAME TO customer;

CREATE VIEW v_customer AS SELECT id, full_name AS name FROM customer;

CREATE TEMP TABLE trek_foreign_key_check (violation TEXT CONSTRAINT foreign_key_violation CHECK (violation IS NULL));
INSERT INTO trek_foreign_key_check SELECT "table" FROM pragma_foreign_key_check;
DROP TABLE temp.trek_foreign_key_check;

COMMIT;

PRAGMA foreign_keys = ON;''', "changes/customer-full-name/deploy.sql")}
<p>Virtual tables (FTS5, R*Tree) are dropped and created again when their definition changes, which loses their rows: the output says so.</p>

<h2>On MySQL, MariaDB and Oracle</h2>
<p>Tables change with <code>ALTER TABLE</code>, foreign keys are added after every table exists, and views, routines and triggers are created again ({link("docs/mysql/#generating", "MySQL and MariaDB")}: without <code>DEFINER</code> and with a <code>DELIMITER</code> where needed; {link("docs/oracle/#generating", "Oracle")}: with <code>CREATE OR REPLACE</code> and a <code>/</code> line).</p>

<h2>Warnings instead of guesses</h2>
<p>Some edits cannot be scripted safely from two catalogs. They are listed at the top of <code>deploy.sql</code> and in the output, and left for you to write:</p>
<ul>
  <li><strong>Data loss</strong>: dropped tables and columns, narrowed types. The output says <code>WITH DATA LOSS</code>.</li>
  <li>Adding a <code>NOT NULL</code> column without a default to a table with rows; making a column <code>NOT NULL</code> while rows hold NULL.</li>
  <li>On SQL Server: changes that need a table rebuild (identity, sparse, ROWGUIDCOL or encryption settings, column order, moving to another filegroup or partition scheme), turning system versioning on or off, changing a partition function's type or direction, and XML, spatial and full-text indexes. Each database's own cases are listed above and on its page.</li>
  <li>A rename is only a guess: check that a column scripted as a rename (<code>sp_rename</code>, <code>RENAME COLUMN</code>) really was renamed.</li>
  <li>Values of this environment's variables in the SQL, such as <code>reporting_local</code> for <code>{{schemas.reporting}}</code>: replace them with the variable if they differ per environment.</li>
</ul>

<h2>Repeatables and other tools' tables</h2>
<p>Views, procedures, functions and triggers (on PostgreSQL: views, materialized views, functions and procedures; on SQLite: views and triggers) that a repeatable script defines are maintained in that script, so they are never put in a change: the output tells you to edit the repeatable. The trek journal, and other tools' journals (<code>flyway_schema_history</code>, <code>SchemaVersions</code>, grate's and RoundhousE's schemas, <code>__EFMigrationsHistory</code>) are left out; add your own with <code>--exclude audit.*</code>.</p>

<h2>The shadow database</h2>
<p>It is created next to your database and dropped afterwards, so the login needs that right: <code>CREATE DATABASE</code> on SQL Server and MySQL or MariaDB, <code>CREATEDB</code> on PostgreSQL (the shadow is created through the server's <code>postgres</code> database), and <code>CREATE USER</code> on Oracle, where the shadow is a temporary user. On SQLite it is a file in the temp folder. A deploy login often lacks those rights, and on Azure SQL Database a new database takes a minute and is billed while it exists: use <code>--shadow-env</code> to build it on another server, such as a local container of the same database. The shadow uses your environment's variables and Always Encrypted keys, so it matches your database except for your edits.</p>

<h2>Comparing any two databases</h2>
{sh('''trek diff-schema -e test --against prod                    # what differs
trek diff-schema -e test --against prod --script sync.sql   # SQL that turns test into prod''')}
<p>The same scripter, on every database, writes a one-off script between two live databases, for example to bring a drifted database back in line. It is not a change: review it, and run it yourself or turn it into one.</p>
""")


def teamwork():
    return doc("docs/teamwork/", "Teams and ordering", "Concurrent development without version collisions, and deploys that cannot interleave.", f"""
<h2>Two developers, same day</h2>
<p>Alice adds <code>add-customer-email</code> and Bob adds <code>add-order-index</code> on separate branches. Each appends a line to <code>trek.plan</code>. With version numbers they would both have picked <code>V12</code>; with names there is nothing to collide on, and git's union merge keeps both lines. <code>trek plan check</code> in CI verifies the merged plan.</p>

<h2>Shared databases and out-of-order changes</h2>
<p>Bob's change reached the shared dev database first. After the merge, Alice's line sits above Bob's in the plan, but Bob's change is already deployed. What happens next is the environment's <code>ordering</code>:</p>
<table>
<tr><th><code>ordering</code></th><th>Behaviour</th><th>Use for</th></tr>
<tr><td><code>dependency</code> (default)</td><td>Deploy Alice's change now (its dependencies are satisfied), flagged out of order. The database is up to date but not certified.</td><td>Shared dev and test databases</td></tr>
<tr><td><code>strict</code></td><td>Refuse. The database must receive changes in exact plan order.</td><td>Production</td></tr>
</table>
<p>Production databases only ever see the merged plan, in order, so they certify. Bring a dev database back to plan order with <code>trek rebase --to &lt;last common change&gt;</code>. Override per run with <code>--ordering strict|dependency</code>.</p>

<h2>Concurrent deploys</h2>
<p>Deploy, revert, baseline and provisioning hold an exclusive lock on the database for the whole run, using what each database offers: <code>sp_getapplock</code> on SQL Server and Azure SQL, an advisory lock on PostgreSQL, a named lock (<code>GET_LOCK</code>) on MySQL and MariaDB, a row in <code>TREK_LOCK</code> held by a second connection on Oracle, and a lock file next to the database on SQLite. A second pipeline waits up to <code>lockTimeoutSeconds</code> (default 300) and then fails with a message naming the lock. Read-only commands (<code>status</code>, <code>verify</code>, <code>log</code>) do not take the lock.</p>

<h2>Recommended workflow</h2>
<ol>
  <li>Each developer works against their own database (<code>local</code> environment).</li>
  <li><code>trek plan check</code> runs on every pull request.</li>
  <li>Merges deploy to a shared test environment (<code>ordering: dependency</code>).</li>
  <li>Releases deploy to production (<code>ordering: strict</code>, <code>protected: true</code>, <code>allowRevert: false</code>) and run <code>trek verify</code>.</li>
</ol>
""")


def repeatables():
    return doc("docs/repeatables/", "Repeatables", "Views, procedures, functions and environment-only scripts that re-run when they change.", f"""
<p>Objects that are defined rather than migrated, such as views, stored procedures, functions and triggers, belong in <code>repeatable/</code>. Write each so it can run again over the previous definition:</p>
<table>
<tr><th>Database</th><th>Write</th></tr>
<tr><td>SQL Server</td><td><code>CREATE OR ALTER VIEW</code>, <code>PROCEDURE</code>, <code>FUNCTION</code>, <code>TRIGGER</code></td></tr>
<tr><td>PostgreSQL</td><td><code>CREATE OR REPLACE VIEW</code>, <code>FUNCTION</code>, <code>PROCEDURE</code>; <code>DROP ... IF EXISTS</code> first when a signature or a view's columns change</td></tr>
<tr><td>MySQL</td><td><code>CREATE OR REPLACE VIEW</code>; <code>DROP PROCEDURE/FUNCTION/TRIGGER IF EXISTS</code>, then <code>CREATE</code> inside <code>DELIMITER</code> lines</td></tr>
<tr><td>MariaDB</td><td><code>CREATE OR REPLACE</code> for views and stored programs</td></tr>
<tr><td>Oracle</td><td><code>CREATE OR REPLACE</code>, with a <code>/</code> line after each PL/SQL object</td></tr>
<tr><td>SQLite</td><td><code>DROP VIEW IF EXISTS</code> / <code>DROP TRIGGER IF EXISTS</code>, then <code>CREATE</code></td></tr>
</table>
<p>After the changes in a deploy, trek applies every repeatable whose hash differs from the one it last applied, each in its own transaction.</p>

<h2 id="reapply">Running them all again</h2>
<p>Two deploys run every repeatable, changed or not:</p>
<ul>
  <li>The first deploy after <code>trek revert</code> of a change. A revert script may have dropped an object a repeatable owns, and the repeatable's text is the same as before, so its hash alone would not bring it back. If a repeatable fails in that deploy, the next one tries again.</li>
  <li><code>trek deploy --reapply-repeatables</code>, for objects dropped outside trek or a database restored from a backup.</li>
</ul>
<p>Running an unchanged repeatable again keeps its stored previous definition, so <code>trek revert --repeatable</code> still goes back to the version before.</p>

<h2>Order</h2>
<p>Repeatables run in path order (ordinal), with declared dependencies first:</p>
{sql('''-- trek:requires views/vActiveCustomer.sql functions/fnFullName.sql
CREATE OR ALTER PROCEDURE dbo.usp_FindCustomer ...   -- SQL Server; the header works the same in every database''', "repeatable/procedures/usp_FindCustomer.sql")}
<p>Names are paths relative to <code>repeatable/</code>, with forward slashes. Cycles and unknown names are reported by <code>plan check</code>.</p>

<h2>Environment-only scripts</h2>
<p>Scripts under <code>environments/&lt;name&gt;/</code> behave like repeatables but run only in that environment, after the shared ones. They are named <code>@&lt;name&gt;/path</code> and may require shared repeatables. Use them for seed data, test users and environment-specific grants. Write them idempotently (<code>MERGE</code>, <code>INSERT ... ON CONFLICT</code>, <code>INSERT IGNORE</code>, <code>IF NOT EXISTS</code>, as your database has them).</p>

<h2>What is recorded</h2>
<p>For each repeatable, the journal keeps the current and previous script and hash, and a <code>repeatable</code> event. Repeatables are not part of the plan certificate: they are re-applied by content, not by position.</p>

<h2 id="revert">Reverting a repeatable</h2>
{sh('''trek revert --repeatable views/vCustomer.sql -e test
trek revert --repeatable views/a.sql --repeatable @test/seed.sql --dry-run''')}
<p>Runs the definition the repeatable had before its last apply (stored in the journal) and records it as current, with a <code>revert</code> event. Running it twice swaps back. Use it to back out a bad view or procedure quickly; the working copy still has the newer version, so the next deploy applies it again unless you fix it too. A repeatable applied only once has nothing to go back to: remove the object with a new change instead.</p>

<h2>Changes or repeatables?</h2>
<ul>
  <li>Tables, columns, indexes, data: <strong>changes</strong> (they need explicit migrations and reverts).</li>
  <li>Views, procedures, functions, triggers: <strong>repeatables</strong> (the latest definition wins).</li>
  <li>Something a change depends on during deploy (for example a function used in a computed column): a <strong>change</strong>, because repeatables run after changes.</li>
</ul>
""")


def temporal_partitions():
    return doc("docs/temporal-partitions/", "SQL Server: temporal tables and partitions", "SQL Server's system-versioned tables and partitioned tables in changes, reverts and fingerprints.", f"""
<p>This page is about SQL Server and Azure SQL. PostgreSQL's declarative partitioning and the other databases' partitioning are ordinary schema in changes too, and {link("docs/generating/", "generated changes")} handle PostgreSQL partitions. On SQL Server both are ordinary schema, so they belong in {link("docs/changes/", "changes")}: deploy creates or alters them, revert undoes it, and both run in the change's transaction. Badger Trek adds three things: a fingerprint that understands them, a lint rule, and a setting for partitions that a job maintains.</p>

<h2 id="temporal">System-versioned (temporal) tables</h2>
{sql('''CREATE TABLE dbo.Price (
    Id int NOT NULL CONSTRAINT PK_Price PRIMARY KEY,
    Amount money NOT NULL,
    ValidFrom datetime2 GENERATED ALWAYS AS ROW START HIDDEN NOT NULL,
    ValidTo datetime2 GENERATED ALWAYS AS ROW END HIDDEN NOT NULL,
    PERIOD FOR SYSTEM_TIME (ValidFrom, ValidTo))
WITH (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.PriceHistory, HISTORY_RETENTION_PERIOD = 2 YEARS));''', "changes/create-price/deploy.sql")}
{sql('''ALTER TABLE dbo.Price SET (SYSTEM_VERSIONING = OFF);
DROP TABLE dbo.Price, dbo.PriceHistory;''', "changes/create-price/revert.sql")}
<ul>
  <li><strong>Name the history table.</strong> Without <code>HISTORY_TABLE</code>, SQL Server calls it <code>MSSQL_TemporalHistoryFor_&lt;object id&gt;</code>, a different name on every server, and a revert script has to look the name up before switching versioning off.</li>
  <li><strong>Changing a temporal table.</strong> Most schema changes go to the table and its history table together. Adding a nullable column or a column with a default works while versioning is on. For anything else, switch it off, change both tables, and switch it on again in the same script, so the change stays atomic:</li>
</ul>
{sql('''ALTER TABLE dbo.Price SET (SYSTEM_VERSIONING = OFF);
ALTER TABLE dbo.Price ALTER COLUMN Amount decimal(19, 4) NOT NULL;
ALTER TABLE dbo.PriceHistory ALTER COLUMN Amount decimal(19, 4) NOT NULL;
ALTER TABLE dbo.Price SET (SYSTEM_VERSIONING = ON (HISTORY_TABLE = dbo.PriceHistory, DATA_CONSISTENCY_CHECK = ON));''', "changes/price-amount-decimal/deploy.sql")}
<p>Lint rule <code>TREK004</code> warns when a script switches versioning off for a table and neither switches it back on nor drops the table. The fingerprint records each table's period columns, versioning state, history table and retention, and the <code>GENERATED ALWAYS</code> and <code>HIDDEN</code> flags of period columns. A history table SQL Server named itself is recorded under the name of its table, so databases built from the same plan fingerprint the same. Reverting a change also reverts the schema; the rows in the history table go with it, so take a copy first if you need them.</p>

<h2 id="partitions">Partitioned tables</h2>
{sql('''CREATE PARTITION FUNCTION pfOrderDate (date) AS RANGE RIGHT FOR VALUES ('2026-01-01', '2026-04-01', '2026-07-01', '2026-10-01');
CREATE PARTITION SCHEME psOrderDate AS PARTITION pfOrderDate ALL TO ({OrderFilegroup});
CREATE TABLE dbo.[Order] (
    OrderDate date NOT NULL,
    Id bigint NOT NULL,
    CONSTRAINT PK_Order PRIMARY KEY (OrderDate, Id)) ON psOrderDate (OrderDate);''', "changes/create-order/deploy.sql")}
{sql('''DROP TABLE dbo.[Order];
DROP PARTITION SCHEME psOrderDate;
DROP PARTITION FUNCTION pfOrderDate;''', "changes/create-order/revert.sql")}
<p>Filegroups often differ per environment (Azure SQL Database only has <code>PRIMARY</code>), so keep them in a {link("docs/variables/", "variable")}, for example <code>OrderFilegroup: "[PRIMARY]"</code> in Azure and <code>"[FG_Orders]"</code> on-premises. Adding a boundary in a change is a normal deploy, and its revert merges it back:</p>
{sql('''ALTER PARTITION SCHEME psOrderDate NEXT USED {OrderFilegroup};
ALTER PARTITION FUNCTION pfOrderDate() SPLIT RANGE ('2027-01-01');''', "changes/orders-2027/deploy.sql")}
{sql('''ALTER PARTITION FUNCTION pfOrderDate() MERGE RANGE ('2027-01-01');''', "changes/orders-2027/revert.sql")}
<p>Splitting or merging a partition that holds rows moves data and locks the table; split ahead of the data, while the partition is still empty. The fingerprint records each function's type, direction and boundary values, each scheme's filegroups, and the scheme and partitioning column of every partitioned table and index.</p>

<h2 id="sliding-window">Partitions maintained by a job</h2>
<p>With a sliding window, a scheduled job splits new partitions and switches out old ones outside trek. Every split would show as schema drift. Tell the environment to leave boundaries out of the fingerprint:</p>
{yaml('''environments:
  prod:
    schemaFingerprint:
      partitionBoundaries: ignore   # include (default) | ignore''', "trek.yaml")}
<p>The fingerprint then records each function's type and direction, and the set of filegroups each scheme uses, so moving a table to another scheme or function is still drift; adding a boundary is not. The setting applies to snapshots taken from then on: deploy once after changing it.</p>

<h2>Upgrading from 0.1</h2>
<p>Version 0.2 records these details for the first time, so a database with temporal or partitioned tables deployed by 0.1 has a fingerprint in the old format. <code>trek verify</code> warns instead of reporting drift until the next deploy records a new fingerprint. Databases without them fingerprint exactly as before.</p>
""")


# ---------------------------------------------------------------- configure

def environments():
    return doc("docs/environments/", "Environments", "trek.yaml: as many environments as you need, named your way, and everything that differs between them.", f"""
{yaml('''provider: sqlserver
defaultEnvironment: dev                # also: TREK_ENV, or --env / -e

variables: {}                         # see Variables

environments:
  _azure:                              # '_' prefix: template, used only through extends
    database: App
    tls: { mode: strict }
    authentication: entraInteractive
    entra: { tenantId: 7f3c1e2a-0000-0000-0000-000000000000 }

  dev:
    extends: _azure
    host: myapp-dev.database.windows.net

  qa:
    extends: _azure
    host: myapp-qa.database.windows.net

  staging:
    extends: _azure
    host: myapp-staging.database.windows.net
    protected: true

  prod:
    extends: _azure
    description: Production
    host: myapp-prod.database.windows.net
    protected: true
    allowRevert: false
    ordering: strict''', "trek.yaml")}

<h2 id="names">Any number, any names</h2>
<p>trek has no built-in list of environments. Define as many as your pipeline has and name them as your team does: <code>integration</code>, <code>qa</code>, <code>uat</code>, <code>staging</code>, <code>preprod</code>, <code>prod-eu</code>, <code>Production_Main</code>. Nothing is special about <code>dev</code> or <code>prod</code>: what an environment allows comes from its settings (<code>protected</code>, <code>allowRevert</code>, <code>ordering</code>), never from its name. The one rule is that a name starting with <code>_</code> is a template, used only through <code>extends</code>. The name is also the <code>environments/&lt;name&gt;/</code> folder for that environment's own scripts and the value of <code>{{env}}</code> in scripts, so stick to names your file system and your SQL are happy with.</p>

<h2>Inheritance</h2>
<p><code>extends</code> names another environment (or template) to start from. Maps merge key by key, so <code>entra:</code> in a child adds to the template's <code>entra:</code>; values and lists are replaced. Chains are allowed, cycles are errors. <code>trek env show -e prod</code> prints the merged result with secrets masked; <code>trek env list</code> shows every environment.</p>

<h2>Settings</h2>
<table>
<tr><th>Key</th><th>Default</th><th>Meaning</th></tr>
<tr><td><code>description</code></td><td></td><td>Shown in <code>env list</code>; <code>{{env.description}}</code></td></tr>
<tr><td><code>host</code>, <code>port</code>, <code>database</code></td><td>the database's usual port (1433, 5432, 3306, 1521)</td><td>Where to connect (SQLite: <code>database</code> is the file)</td></tr>
<tr><td><code>connectionString</code></td><td></td><td>A connection string for the database's driver; the fields above override it</td></tr>
<tr><td><code>authentication</code>, <code>user</code>, <code>password</code>, <code>entra</code></td><td></td><td>{link("docs/authentication/", "Authentication")}</td></tr>
<tr><td><code>tls</code>, <code>connectionProperties</code>, <code>ssh</code></td><td></td><td>{link("docs/connections/", "Connection settings")}</td></tr>
<tr><td><code>protected</code></td><td><code>false</code></td><td>Deploy, revert, rebase, baseline and destructive provisioning require typing the environment name, or <code>--yes</code></td></tr>
<tr><td><code>allowRevert</code></td><td><code>true</code></td><td><code>false</code> refuses revert and rebase</td></tr>
<tr><td><code>ordering</code></td><td><code>dependency</code></td><td><code>dependency</code> or <code>strict</code> ({link("docs/teamwork/", "Teams")})</td></tr>
<tr><td><code>stateSchema</code></td><td><code>trek</code></td><td>Schema (or, on MySQL, MariaDB, Oracle and SQLite, table prefix) for the {link("docs/journal/", "journal tables")}</td></tr>
<tr><td><code>scope</code></td><td>everything</td><td>The part of the database this project owns, for a database several projects share ({link("docs/drift/#scope", "Scope")}). Also allowed at the top of <code>trek.yaml</code>, for every environment</td></tr>
<tr><td><code>commandTimeoutSeconds</code></td><td>driver default (30)</td><td>Per-batch timeout</td></tr>
<tr><td><code>lockTimeoutSeconds</code></td><td><code>300</code></td><td>Wait for another deployer</td></tr>
<tr><td><code>variables</code></td><td></td><td>Environment-specific {link("docs/variables/", "variables")}</td></tr>
<tr><td><code>alwaysEncrypted</code></td><td></td><td>SQL Server: {link("docs/always-encrypted/", "Always Encrypted keys")}</td></tr>
<tr><td><code>schemaFingerprint</code></td><td></td><td><code>partitionBoundaries: ignore</code> for databases whose partitions a job splits and merges ({link("docs/temporal-partitions/#sliding-window", "Partitions")})</td></tr>
</table>
<p>The example is for SQL Server on Azure; each database's page has one for it, with its own sign-in and connection settings.</p>
<p>Unknown keys inside known blocks (for example a misspelled <code>entra.tennantId</code>) are errors, so typos never silently fall back to defaults.</p>

<h2>Secrets</h2>
<p>Any value can reference <code>${{env:NAME}}</code> (an environment variable) or <code>${{file:path}}</code> (a file, such as a mounted secret). They are resolved only for the environment being used, so a missing production secret never breaks a dev run. Never commit passwords; <code>trek.yaml</code> belongs in source control.</p>

<h2>Database ownership</h2>
<p>The first deploy records the environment name in the database. If you later run as a different environment against that database (for example prod settings pointing at a test server after a copy-paste mistake), trek refuses:</p>
{code('''error: This database belongs to environment 'test', but you are running as 'prod'. Check --env and the
connection settings. If the database was intentionally copied (e.g. prod restored into test), pass --claim-environment.''')}
<p><code>--claim-environment</code> re-records the database under the new name. Every journal event also records the environment that wrote it.</p>

<h2>Environment-only scripts</h2>
<p>See {link("docs/repeatables/", "Repeatables")}: <code>environments/&lt;name&gt;/**/*.sql</code> runs only there.</p>
""")


def authentication():
    rows = [
        ("password", "SQL login", "<code>user</code>, <code>password</code>", ""),
        ("integrated", "Windows SSPI, or Kerberos on macOS/Linux", "", "Run <code>kinit user@REALM</code> first on macOS/Linux"),
        ("entraInteractive", "Browser sign-in", "<code>tenantId</code>, <code>loginHint</code>, <code>clientId</code>", "<strong>MFA and Conditional Access.</strong> Token cached between runs"),
        ("entraDeviceCode", "Code in the terminal, sign in on any device", "<code>tenantId</code>", "<strong>MFA.</strong> Works over SSH; cached between runs"),
        ("entraDefault", "DefaultAzureCredential chain", "<code>tenantId</code>, <code>clientId</code> (managed identity)", "Environment, workload identity, managed identity, Visual Studio, Azure CLI, PowerShell, azd"),
        ("entraAzureCli", "The <code>az login</code> account", "<code>tenantId</code>", "MFA happens in the CLI"),
        ("entraAzurePowerShell", "The <code>Connect-AzAccount</code> account", "<code>tenantId</code>", ""),
        ("entraAzureDeveloperCli", "The <code>azd auth login</code> account", "<code>tenantId</code>", ""),
        ("entraManagedIdentity", "Managed identity", "user-assigned: <code>clientId</code>, <code>managedIdentityObjectId</code> or <code>managedIdentityResourceId</code>", "VMs, App Service, Functions, Container Apps, AKS"),
        ("entraServicePrincipal", "App registration secret", "<code>tenantId</code>, <code>clientId</code>, <code>clientSecret</code>", ""),
        ("entraServicePrincipalCertificate", "App registration certificate", "<code>tenantId</code>, <code>clientId</code>, <code>certificatePath</code> (+ <code>certificatePassword</code>) or <code>certificateThumbprint</code>", "PFX or PEM; thumbprint = Windows certificate store; <code>sendCertificateChain</code> for SN+I"),
        ("entraWorkloadIdentity", "Federated workload identity", "<code>tenantId</code>, <code>clientId</code>", "AKS and other OIDC issuers (<code>AZURE_FEDERATED_TOKEN_FILE</code>)"),
        ("entraAzurePipelines", "Azure DevOps service connection", "<code>tenantId</code>, <code>clientId</code>, <code>serviceConnectionId</code>, <code>systemAccessToken</code>", "Workload identity federation, no secret"),
        ("entraEnvironment", "Environment variables", "", "<code>AZURE_TENANT_ID</code>, <code>AZURE_CLIENT_ID</code>, <code>AZURE_CLIENT_SECRET</code> or <code>AZURE_CLIENT_CERTIFICATE_PATH</code>"),
        ("entraAccessToken", "A token you already have", "<code>accessToken</code>", "e.g. <code>${env:SQL_TOKEN}</code> from <code>az account get-access-token</code>"),
        ("entraIntegrated", "Entra Integrated (federated domain)", "<code>user</code> (optional)", "Native SqlClient"),
        ("entraPassword", "Entra user name and password", "<code>user</code>, <code>password</code>", "No MFA; deprecated by Microsoft; prints a warning"),
    ]
    table = "<table><tr><th><code>authentication</code></th><th>Signs in with</th><th>Settings</th><th>Notes</th></tr>" + "".join(
        f"<tr><td><code>{a}</code></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in rows) + "</table>"
    return doc("docs/authentication/", "Authentication", "Passwords, Windows and Kerberos, wallets and certificates, and Microsoft Entra ID with MFA, for each database.", f"""
<p>Each environment says how trek signs in with <code>authentication</code>. What each database accepts:</p>
<table>
<tr><th>Database</th><th>Sign-in</th></tr>
<tr><td>SQL Server and Azure SQL</td><td>SQL logins (<code>password</code>), Windows and Kerberos (<code>integrated</code>), and every Microsoft Entra ID flow, MFA included (below)</td></tr>
<tr><td>{link("docs/postgresql/", "PostgreSQL")}</td><td><code>password</code> (SCRAM or MD5), Kerberos (<code>integrated</code>), client certificates, and Entra ID for Azure Database for PostgreSQL (the token is sent as the password)</td></tr>
<tr><td>{link("docs/mysql/", "MySQL")}</td><td><code>password</code>, and Entra ID for Azure Database for MySQL (the token is sent as the password)</td></tr>
<tr><td>{link("docs/mariadb/", "MariaDB")}</td><td><code>password</code></td></tr>
<tr><td>{link("docs/oracle/", "Oracle")}</td><td><code>password</code>, over TCPS with a wallet where needed</td></tr>
<tr><td>{link("docs/sqlite/", "SQLite")}</td><td>None: a file, opened with the permissions of the user running trek</td></tr>
</table>
<p>Never put passwords in <code>trek.yaml</code>: use <code>${{env:NAME}}</code> or <code>${{file:path}}</code> ({link("docs/environments/", "Environments")}).</p>

<h2 id="entra">Microsoft Entra ID</h2>
<p>These flows work for SQL Server and Azure SQL; the <code>entra*</code> flows that get a token without a SQL Server driver feature (all but <code>entraIntegrated</code> and <code>entraPassword</code>) also work for Azure Database for PostgreSQL and Azure Database for MySQL.</p>
{table}
<p>Settings marked in the table go under <code>entra:</code> (except <code>user</code> and <code>password</code>). <code>integrated</code> is Windows SSPI or Kerberos for SQL Server, and Kerberos (GSSAPI) for PostgreSQL.</p>

<h2>MFA without signing in every time</h2>
{yaml('''environments:
  dev:
    host: myapp-dev.database.windows.net
    database: App
    authentication: entraInteractive
    entra:
      tenantId: 7f3c1e2a-0000-0000-0000-000000000000
      loginHint: you@contoso.com''', "trek.yaml")}
<p>The first run opens a browser for sign-in, MFA included. The token is kept in the operating system's encrypted store (Keychain on macOS, DPAPI on Windows, libsecret on Linux) and a small sign-in record (account and tenant ids, no tokens) is saved in <code>~/.trek/auth/</code>, so later runs are silent until the refresh token expires. <code>trek auth clear</code> forgets saved sign-ins. Set <code>entra.tokenCache: memory</code> to sign in on every run. Without a browser (SSH sessions), use <code>entraDeviceCode</code>.</p>

<h2>More <code>entra</code> settings</h2>
<table>
<tr><th>Key</th><th>Meaning</th></tr>
<tr><td><code>authorityHost</code></td><td><code>azurePublicCloud</code> (default), <code>azureGovernment</code>, <code>azureChina</code>, or an authority URL</td></tr>
<tr><td><code>additionallyAllowedTenants</code></td><td>Other tenants the credential may get tokens for</td></tr>
<tr><td><code>tokenCache</code></td><td><code>persistent</code> (default) or <code>memory</code></td></tr>
<tr><td><code>allowUnencryptedTokenCache</code></td><td>Linux without libsecret: allow an unencrypted cache file (off by default)</td></tr>
<tr><td><code>scope</code></td><td>Override the token audience (default: what the server asks for, normally <code>https://database.windows.net/.default</code>)</td></tr>
<tr><td><code>timeoutSeconds</code></td><td>Limit for interactive sign-in and CLI credential processes</td></tr>
</table>

<h2>Examples</h2>
{yaml('''  ci:
    authentication: entraServicePrincipalCertificate
    entra:
      tenantId: 7f3c1e2a-0000-0000-0000-000000000000
      clientId: 0a1b2c3d-0000-0000-0000-000000000000
      certificatePath: ${env:DEPLOY_CERT_PATH}
      certificatePassword: ${env:DEPLOY_CERT_PASSWORD}

  appservice:
    authentication: entraManagedIdentity
    entra: { clientId: 9d8c7b6a-0000-0000-0000-000000000000 }   # user-assigned; omit for system-assigned

  gov:
    host: myapp.database.usgovcloudapi.net
    authentication: entraDefault
    entra: { authorityHost: azureGovernment }

  corp:
    host: sql01.corp.contoso.com
    authentication: integrated''')}

<h2>Raw connection strings</h2>
<p>On SQL Server, a <code>connectionString</code> with <code>Authentication=Active Directory Interactive</code> (or any other SqlClient Entra mode) also works; trek registers SqlClient's own Entra provider. Setting <code>authentication:</code> takes precedence and removes conflicting keywords from the string.</p>

<h2>Checking sign-in</h2>
<p><code>trek doctor</code> gets a token before connecting, so you can tell an identity problem from a network or permission problem:</p>
{code('''provider       SQL Server / Azure SQL
environment    prod (protected)
auth           EntraInteractive
entra token    ok, expires 2026-11-03 19:22Z
server         Azure SQL Database 12.0.2000.8 (SQL Azure)
login          you@contoso.com
database       App
encrypted      TRUE
recorded env   prod
journal        14 change(s) deployed
connection ok.''')}
<p><code>trek doctor</code> does the same for every database: sign-in, connection, server version and journal, reported separately. On SQL Server, the Entra identity needs a database user (<code>CREATE USER [you@contoso.com] FROM EXTERNAL PROVIDER</code>) with rights to run your changes and to create the <code>trek</code> schema on first deploy.</p>
""")


def connections():
    return doc("docs/connections/", "Connection settings", "TLS, any driver setting, and SSH tunnels, for every database.", f"""
<p>The same settings work for every database with a server; trek maps them to that database's driver. SQLite is a file, so only <code>database</code> and <code>connectionProperties</code> apply ({link("docs/sqlite/", "SQLite")}).</p>

<h2>TLS</h2>
<p><code>tls.mode</code> is one of <code>disabled</code>, <code>optional</code>, <code>mandatory</code> (encrypted) and <code>strict</code> (encrypted, and the server's certificate and name checked). <code>tls.serverCertificate</code> pins a certificate or names the CA to trust.</p>
<table>
<tr><th>Database</th><th>How it maps</th></tr>
<tr><td>SQL Server and Azure SQL</td><td>SqlClient's <code>Encrypt</code>: <code>strict</code> is TDS 8.0. Also <code>hostNameInCertificate</code> and <code>trustServerCertificate</code> (local development only)</td></tr>
<tr><td>{link("docs/postgresql/", "PostgreSQL")}</td><td>Npgsql's <code>SSL Mode</code>: Disable, Prefer, Require (VerifyCA with <code>serverCertificate</code>), VerifyFull</td></tr>
<tr><td>{link("docs/mysql/", "MySQL")} and {link("docs/mariadb/", "MariaDB")}</td><td>MySqlConnector's <code>SslMode</code></td></tr>
<tr><td>{link("docs/oracle/#connecting", "Oracle")}</td><td><code>mandatory</code> and <code>strict</code> connect over TCPS, with certificates from an Oracle wallet (<code>connectionProperties: Wallet_Location</code>)</td></tr>
</table>
{yaml('''tls:
  mode: strict                       # disabled | optional | mandatory | strict
  serverCertificate: certs/ca.pem    # pin the certificate, or the CA to trust''')}

<h2>Any driver setting</h2>
<p><code>connectionProperties</code> accepts every connection-string keyword of the database's driver and applies them last, over everything else: SqlClient for SQL Server, Npgsql for PostgreSQL, MySqlConnector for MySQL and MariaDB, ODP.NET for Oracle, Microsoft.Data.Sqlite for SQLite. Invalid keywords or values are reported by <code>trek doctor</code> and before connecting.</p>
{yaml('''connectionProperties:                 # PostgreSQL (Npgsql)
  Host: pg1,pg2,pg3                   # a primary and its standbys
  Target Session Attributes: primary
  Timeout: 30
  Application Name: release-pipeline''')}
<p>SQL Server (SqlClient):</p>
{yaml('''connectionProperties:
  Connect Retry Count: 3
  Connect Retry Interval: 10
  Connect Timeout: 30
  Command Timeout: 120
  ApplicationIntent: ReadWrite
  Multi Subnet Failover: true
  Failover Partner: sql02
  Server SPN: MSSQLSvc/sql01.corp.contoso.com:1433
  IP Address Preference: IPv4First
  Max Pool Size: 10
  Application Name: release-pipeline''')}
<p>Common Azure SQL choices: <code>Connect Retry Count</code> and <code>Connect Retry Interval</code> for transient faults, <code>Multi Subnet Failover</code> for failover groups, <code>tls.mode: strict</code> where supported. SQL Server Express LocalDB (Windows) works with <code>host: (localdb)\\MSSQLLocalDB</code> and <code>authentication: integrated</code>; see {link("docs/sqlserver/", "SQL Server")}.</p>

<h2>SSH tunnels</h2>
<p>Reach a database behind a bastion host: SQL Server, PostgreSQL, MySQL, MariaDB or Oracle. Badger Trek opens a local port forward and connects through it; TLS is still validated against the real server name.</p>
{yaml('''ssh:
  host: bastion.example.com
  port: 22
  user: deploy
  privateKeyFile: ~/.ssh/id_ed25519
  privateKeyPassphrase: ${env:SSH_KEY_PASSPHRASE}
  # password: ${env:SSH_PASSWORD}
  # knownHostsFile: ~/.ssh/known_hosts          (default)
  # hostKeyFingerprint: SHA256:abc...           (pin instead of known_hosts)''')}
<p>The bastion's host key must be in <code>known_hosts</code> (<code>ssh-keyscan bastion.example.com &gt;&gt; ~/.ssh/known_hosts</code>) or pinned with <code>hostKeyFingerprint</code>. <code>insecureSkipHostKeyCheck: true</code> exists for throwaway environments and prints a warning every time.</p>

<h2>Overriding for one run</h2>
<p><code>--connection-string "..."</code> connects exactly as the string says: it replaces the environment's host, port, database, sign-in (<code>authentication</code>, <code>user</code>, <code>password</code>) and <code>tls</code>, so a string with a user and password signs in as that user even when the environment says <code>authentication: integrated</code>. The environment's other settings (<code>connectionProperties</code>, <code>ssh</code>, variables, policies) still apply.</p>
""")


def variables():
    builtins = [
        ("{env}", "{env.name}", "Environment name"), ("{env.description}", "", "Environment description"),
        ("{db}", "{db.name}", "Database name"), ("{db.host}", "", "Server host"), ("{db.port}", "", "Server port"),
        ("{change}", "{change.name}", "Current change or repeatable"), ("{change.kind}", "", "deploy, revert, verify or repeatable"),
        ("{change.hash}", "", "The change's script hash"), ("{trek.provider}", "", "Provider id (sqlserver, postgresql, mysql, mariadb, oracle or sqlite)"),
        ("{trek.version}", "", "Tool version"), ("{trek.schema}", "", "Journal schema"), ("{plan.head}", "", "Plan head chain id"),
        ("{deploy.user}", "", "OS user running trek *"), ("{deploy.host}", "", "Machine running trek *"),
        ("{deploy.utc}", "", "Run start, ISO 8601 UTC *"), ("{deploy.date}", "", "Run start date, UTC *"), ("{deploy.id}", "", "Unique id of the run *"),
    ]
    table = "<table><tr><th>Variable</th><th>Also</th><th>Value</th></tr>" + "".join(
        f"<tr><td><code>{a}</code></td><td>{f'<code>{b}</code>' if b else ''}</td><td>{c}</td></tr>" for a, b, c in builtins) + "</table>"
    return doc("docs/variables/", "Variables", "Scripts are preprocessed: {env}, {db}, your own variables, and $(sqlcmd) syntax.", f"""
<p>Before a script reaches the database, trek replaces variables in it:</p>
{sql('''SELECT * FROM calc_{env}.table1;        -- test:  SELECT * FROM calc_test.table1;
SELECT * FROM calc_$(env).table1;       -- the same, sqlcmd syntax''')}
<p>Variables work the same way in every database's scripts.</p>

<h2>Syntax</h2>
<table>
<tr><th>Write</th><th>Gets</th></tr>
<tr><td><code>{{name}}</code>, <code>{{group.name}}</code></td><td>The variable's value</td></tr>
<tr><td><code>{{var.name}}</code></td><td>A user variable, explicitly</td></tr>
<tr><td><code>$(name)</code></td><td>The same variables, sqlcmd style</td></tr>
<tr><td><code>{{{{name}}}}</code></td><td>A literal <code>{{name}}</code></td></tr>
<tr><td><code>-- trek:preprocess off</code> as the first line</td><td>The script untouched</td></tr>
</table>
<p>Only an identifier directly inside the braces is a variable. ODBC escapes (<code>{{fn NOW()}}</code>, <code>{{d '2026-01-01'}}</code>), JSON (<code>'{{"a":1}}'</code>) and format strings (<code>'{{0}}'</code>) are left alone. Names are case-insensitive.</p>

<h2>Built-in variables</h2>
{table}
<p>* Per-run values: a script that uses them renders differently on every run, so it is not tracked by rendered hash. The names <code>env</code>, <code>db</code>, <code>change</code>, <code>trek</code>, <code>plan</code> and <code>deploy</code> (and anything under them) are reserved.</p>

<h2>Your variables</h2>
{yaml('''variables:                       # every environment
  AppRole: app_reader
  schemas:                       # groups become {schemas.calc}, {schemas.stage}
    calc: calc_{env}             # values may use other variables and built-ins
    stage: stage_{env}
  calcTable: "[{schemas.calc}].[table1]"

environments:
  prod:
    variables:                   # this environment only; wins over the shared ones
      AppRole: app_reader_prod
      Region: ${env:DEPLOY_REGION} # secrets and env vars work here too''', "trek.yaml")}
<p>Precedence, lowest to highest: shared <code>variables</code>, the environment's <code>variables</code> (including what it inherits through <code>extends</code>), then <code>--var name=value</code> on the command line. Circular references are errors.</p>
<p class="callout"><strong>YAML tip:</strong> in an inline map (<code>{{ a: b }}</code>), braces are YAML syntax, so quote values that contain variables: <code>{{ calc: "calc_{{env}}" }}</code>. In block style (one key per line) no quotes are needed.</p>

<h2>Unknown variables</h2>
<p>An unknown <code>{{name}}</code> or <code>$(name)</code> is an error that names the script and line, so a typo never reaches the database. If your scripts contain many literal braces, set <code>preprocessor.unknown: keep</code> to leave unknown <code>{{name}}</code> tokens as they are (unknown built-ins such as <code>{{env.nmae}}</code> are still errors).</p>
{yaml('''preprocessor:
  unknown: error        # error (default) | keep
  sqlcmdSyntax: true    # expand $(name) too (default)''', "trek.yaml")}
<p><code>trek plan check</code> also fails when a script uses a variable that some environment does not define, and names those environments.</p>

<h2>Seeing the result</h2>
{sh('''trek vars -e prod                        # every variable: value, source, description
trek render create-calc-schema -e prod   # the exact SQL prod will receive
trek render create-calc-schema -e prod --kind revert
trek deploy -e prod --script review.sql  # all pending changes, rendered, for review''')}

<h2>Variables and certification</h2>
<p>Raw scripts are hashed and certified, so the same change certifies identically in every environment. The rendered SQL is hashed separately per environment (see {link("docs/certification/", "Hash certification")}). If a variable's value changes after a change was deployed, <code>verify</code> reports it and <code>revert</code> refuses unless you pass <code>--allow-variable-drift</code>.</p>
""")


def always_encrypted():
    return doc("docs/always-encrypted/", "SQL Server: Always Encrypted", "Column master keys and column encryption keys per environment, provisioned and rotated by trek.", f"""
<p>Always Encrypted keys are a classic per-environment difference: production's column master key lives in production's Key Vault, test's somewhere else. Change scripts should not contain key paths or encrypted key values. Badger Trek splits it cleanly:</p>
<ul>
  <li>Scripts reference a <strong>column encryption key name</strong> (the same in every environment).</li>
  <li>Each environment maps that name to <strong>its own column master key</strong> in <code>trek.yaml</code>.</li>
  <li>Before changes run, trek <strong>creates</strong> missing keys and <strong>rotates</strong> keys whose master key changed.</li>
</ul>

{sql('''ALTER TABLE dbo.Customer ADD Ssn char(11) COLLATE Latin1_General_BIN2
    ENCRYPTED WITH (COLUMN_ENCRYPTION_KEY = CEK_Customer, ENCRYPTION_TYPE = Deterministic,
                    ALGORITHM = 'AEAD_AES_256_CBC_HMAC_SHA_256') NULL;''', "changes/add-customer-ssn/deploy.sql")}
{yaml('''environments:
  test:
    alwaysEncrypted:
      columnMasterKeys:
        CMK_Test:
          keyStore: AZURE_KEY_VAULT
          keyPath: https://myapp-test-kv.vault.azure.net/keys/cmk/1a2b3c4d
      columnEncryptionKeys:
        CEK_Customer: { columnMasterKey: CMK_Test }

  prod:
    alwaysEncrypted:
      attestation: { protocol: AAS, url: "https://myapp.weu.attest.azure.net/attest/SgxEnclave" }
      keyStores:
        azureKeyVault:
          authentication: entraManagedIdentity     # optional: a different identity for Key Vault
          entra: { clientId: 9d8c7b6a-0000-0000-0000-000000000000 }
          trustedEndpoints: [vault.azure.net, managedhsm.azure.net]
      columnMasterKeys:
        CMK_Prod_2026:
          keyStore: AZURE_KEY_VAULT
          keyPath: https://myapp-prod-kv.vault.azure.net/keys/cmk/9f8e7d6c
          enclaveComputations: true
      columnEncryptionKeys:
        CEK_Customer: { columnMasterKey: CMK_Prod_2026 }''', "trek.yaml")}

<h2>Settings</h2>
<table>
<tr><th>Key</th><th>Meaning</th></tr>
<tr><td><code>enabled</code></td><td>Default <code>true</code>: the connection uses <code>Column Encryption Setting=Enabled</code></td></tr>
<tr><td><code>attestation</code></td><td><code>protocol</code> (<code>AAS</code>, <code>HGS</code>, <code>None</code>) and <code>url</code> for secure enclaves</td></tr>
<tr><td><code>keyStores.azureKeyVault</code></td><td>Optional <code>authentication</code> and <code>entra</code> for Key Vault (default: the environment's Entra identity, otherwise <code>entraDefault</code>), <code>trustedEndpoints</code> for sovereign clouds and Managed HSM</td></tr>
<tr><td><code>keyStores.custom</code></td><td>List of <code>name</code>, <code>assembly</code> (path relative to the project) and <code>type</code>: your own <code>SqlColumnEncryptionKeyStoreProvider</code>, e.g. an HSM</td></tr>
<tr><td><code>columnMasterKeys.&lt;name&gt;</code></td><td><code>keyStore</code>, <code>keyPath</code>, <code>enclaveComputations</code></td></tr>
<tr><td><code>columnEncryptionKeys.&lt;name&gt;</code></td><td><code>columnMasterKey</code>: which CMK protects it in this environment</td></tr>
</table>
<p>Key stores: <code>AZURE_KEY_VAULT</code> (Key Vault and Managed HSM), <code>MSSQL_CERTIFICATE_STORE</code>, <code>MSSQL_CNG_STORE</code>, <code>MSSQL_CSP_PROVIDER</code> (these three on Windows only), or a custom name. Short aliases: <code>azureKeyVault</code>, <code>certificateStore</code>, <code>cng</code>, <code>csp</code>.</p>

<h2>What deploy does</h2>
<ol>
  <li>Compares the configuration with <code>sys.column_master_keys</code> and <code>sys.column_encryption_keys</code>.</li>
  <li>Creates missing column master keys. Enclave-enabled keys are signed with the key itself.</li>
  <li>Creates missing column encryption keys: a new random 256-bit key, encrypted on your machine with the column master key (RSA-OAEP). The plaintext key never leaves the process and is never logged.</li>
  <li>Runs your changes.</li>
</ol>
<p>Your identity needs <em>wrap/unwrap/sign</em> rights on the key (Key Vault crypto user) and <code>ALTER ANY COLUMN MASTER KEY</code> / <code>ALTER ANY COLUMN ENCRYPTION KEY</code> in the database.</p>

<h2>Rotating a column master key</h2>
<ol>
  <li>Create the new key in Key Vault and add it under <code>columnMasterKeys</code> with a new name.</li>
  <li>Point the column encryption key at it: <code>CEK_Customer: {{ columnMasterKey: CMK_Prod_2027 }}</code>.</li>
  <li><code>trek deploy</code> (or <code>trek env provision</code>) adds a second value to the CEK: the same data key, decrypted with the old CMK and re-encrypted with the new one. Data does not change; both keys work.</li>
  <li>When every application can reach the new key, run <code>trek env provision --allow-destructive</code> to drop the value protected by the old CMK. This asks for confirmation.</li>
</ol>
{sh('''trek env status -e prod''')}
{code('''  = column master key CMK_Prod_2026: AZURE_KEY_VAULT key path matches
  + column master key CMK_Prod_2027: create column master key in AZURE_KEY_VAULT
  + column encryption key CEK_Customer: add value protected by CMK_Prod_2027 (rotation from CMK_Prod_2026)
  - column encryption key CEK_Customer: drop value protected by old column master key CMK_Prod_2026 (rotation complete)''')}

<h2>Conflicts</h2>
<p>SQL Server cannot change a column master key's key path. If the database has <code>CMK_Prod_2026</code> pointing somewhere other than your configuration, trek stops with a conflict instead of guessing. Define a new CMK name and rotate. Keys that exist in the database but not in your configuration are reported for information and never dropped.</p>

<h2>Fingerprints across environments</h2>
<p>The schema fingerprint records which CEK name protects each encrypted column, never key paths or values, so environments with different keys still produce the same fingerprint for the same schema.</p>
""")


# ---------------------------------------------------------------- operate

def commands():
    cmds = [
        ("init", "[--provider sqlserver|postgresql|mysql|mariadb|oracle|sqlite] [--no-agents-file]", "Create trek.yaml, trek.plan, folders, .gitattributes and AGENTS.md (instructions for AI assistants)."),
        ("add &lt;name&gt;", "[-r|--requires a b] [-n|--note text] [--notx] [--irreversible] [--author name]", "Scaffold changes/&lt;name&gt;/ and append it to the plan. The author recorded in the plan is --author, else TREK_AUTHOR, else git's user.name."),
        ("add &lt;name&gt; --from-diff", "[--shadow-env env] [--keep-shadow] [--exclude schema.name…] [--dry-run] [--no-record] [-r …] [-n …]", "Generate deploy.sql and revert.sql from schema edits made in the environment's database, compared with a shadow database built from the plan; records the change as applied there."),
        ("tag &lt;name&gt;", "", "Tag the last change in the plan (use as @name)."),
        ("plan check", "", "Validate plan, folders, lint and variable definitions. No database."),
        ("plan show", "", "Changes with script hashes and chain ids; the plan head. No database."),
        ("status", "[--exit-code]", "Plan versus database: pending, applied, edited, orphans, certified. --exit-code returns 3 when not up to date."),
        ("deploy", "[--to change|@tag] [--dry-run] [--script file] [--ordering dependency|strict] [--reapply-repeatables] [-y]", "Provision environment resources, deploy pending changes, apply changed repeatables (all of them after a revert, or with --reapply-repeatables), record a schema fingerprint. --script writes a reviewable SQL file instead."),
        ("revert", "--to x | --last n | --all | --repeatable name… [--dry-run] [-y] [--allow-variable-drift]", "Revert with the scripts stored at deploy time; --repeatable restores a repeatable's previous definition."),
        ("rebase", "--to x [-y] [--allow-variable-drift]", "Revert to x, then deploy to the head."),
        ("rework &lt;change&gt;", "[--as name] [-n|--note text]", "Add a change that supersedes a deployed one: a copy of its deploy script to edit, with a revert that restores it."),
        ("repair", "[changes…] | --all [--reason text] [--dry-run] [-y]", "Accept edits to deployed changes without running SQL; re-chains and re-certifies the journal."),
        ("bundle create", "[-o file] [--no-config]", "Write a hash-verified bundle of the project. No database."),
        ("bundle verify &lt;file&gt;", "", "Check every file in a bundle against its manifest. No database."),
        ("diff-schema", "[--against env] [--exit-code] [--script file]", "Schema differences: live versus the schema recorded after the last deploy, or versus another environment. --exit-code returns 3 when they differ; --script writes SQL that turns this database into the other."),
        ("verify", "", "Hashes versus working copy, rendered-SQL drift, verify scripts (rolled back), schema drift. Exit 1 on problems."),
        ("log", "[-n|--limit 50]", "Deploy, revert, fail, repeatable and resource events, newest first."),
        ("baseline", "--to x | --from flyway|dbup|ef|grate|roundhouse|sqitch|sqlproj [--journal schema.table] [--skip-checksums] [-y]", "Record changes as applied without running them: up to x, or as far as the old tool's journal in the database says (with repeatables it already applied, or whose live definition matches). --from sqlproj: the database was published from the SQL project."),
        ("import flyway &lt;folder&gt;", "[--config file] [--location dir…] [--provider sqlserver|postgresql|oracle|sqlite] [--dry-run]", "Convert a Flyway project into a new trek project (written to -C). No database."),
        ("import dbup &lt;folder&gt;", "[--file-names] [--run-always glob…] [--no-variables] [--var name=value…] [--dry-run]", "Convert DbUp scripts into a new trek project (written to -C). No database."),
        ("import ef &lt;project folder|up.sql&gt;", "[--down down.sql] [--context name] [--startup-project dir] [--provider …] [--dry-run]", "Convert Entity Framework Core migrations into a new trek project: runs dotnet ef in the project (which builds it), or reads scripts from dotnet ef migrations script. No database."),
        ("import grate &lt;folder&gt;", "[--folder key=name…] [--environment name…] [--ignore-directory-names] [--no-tokens] [--var name=value…] [--dry-run]", "Convert a grate or RoundhousE scripts folder into a new trek project. No database."),
        ("import sqitch &lt;folder&gt;", "[--engine name] [--provider …] [--dry-run]", "Convert a Sqitch project into a new trek project. No database."),
        ("import sqlproj &lt;file.sqlproj|folder&gt;", "[--dry-run]", "Convert an SSDT / SQL Database Project into a new SQL Server trek project: one change or repeatable per object, in dependency order. No database."),
        ("convert schema --out &lt;folder&gt;", "--to p [--from-provider p] [--names lower|upper|snake|keep] [--case-sensitive] [--exclude glob…] [--dry-run]", "Read a SQL Server, PostgreSQL, MySQL, MariaDB, Oracle or SQLite database's catalog and write a new project for the provider named by --to: tables, keys and indexes as changes; views, routines and triggers translated as repeatables; CONVERSION.md listing what to review."),
        ("convert data --target &lt;folder&gt;", "[--target-env env] [--from-provider p] [--tables glob…] [--truncate]", "Copy every table's rows into the deployed, converted project's database, then compare row counts."),
        ("vars", "", "Every variable for the environment: value, source, description."),
        ("render &lt;name&gt;", "[-k|--kind deploy|revert|verify]", "Print a change or repeatable exactly as it would run."),
        ("ai-guide", "", "Print the guide for AI assistants writing changes (Markdown). No database."),
        ("mcp", "", "Run an MCP server over stdio for AI assistants: tools that read and write this project's files. No database. See " + link("docs/ai/", "AI assistants") + "."),
        ("env list", "", "Environments and templates."),
        ("env show", "", "The selected environment, merged, secrets masked."),
        ("env status", "", "Environment resources (Always Encrypted keys) versus the database."),
        ("env provision", "[--dry-run] [--allow-destructive] [-y]", "Create or rotate environment resources without deploying changes."),
        ("auth clear", "", "Forget saved Entra sign-ins."),
        ("doctor", "", "Configuration, Entra token, connection, server facts, journal, resources."),
    ]
    table = "<table><tr><th>Command</th><th>Options</th><th>Does</th></tr>" + "".join(
        f"<tr><td><code>trek {c}</code></td><td>{f'<code>{o}</code>' if o else ''}</td><td>{d}</td></tr>" for c, o, d in cmds) + "</table>"
    return doc("docs/commands/", "Command reference", f"Every trek command and option (version {VERSION}).", f"""
{table}

<h2>Global options</h2>
<table>
<tr><th>Option</th><th>Meaning</th></tr>
<tr><td><code>-C, --project &lt;dir&gt;</code></td><td>Project folder (default: current folder)</td></tr>
<tr><td><code>-e, --env &lt;name&gt;</code></td><td>Environment (default: <code>TREK_ENV</code>, then <code>defaultEnvironment</code>, then the only one)</td></tr>
<tr><td><code>--var name=value</code></td><td>Script variable; repeatable; overrides trek.yaml</td></tr>
<tr><td><code>--connection-string "..."</code></td><td>Connect exactly here for this run</td></tr>
<tr><td><code>--bundle &lt;file&gt;</code></td><td>Take the plan and scripts from a verified bundle instead of the project folder (and <code>trek.yaml</code> too, when bundled)</td></tr>
<tr><td><code>--claim-environment</code></td><td>Accept a database recorded under another environment and re-record it</td></tr>
<tr><td><code>--json</code></td><td>Machine-readable output on stdout (warnings go to stderr)</td></tr>
<tr><td><code>-v, --verbose</code></td><td>Server messages (PRINT), fingerprints, tunnel details</td></tr>
<tr><td><code>--no-color</code></td><td>No ANSI colors; <code>NO_COLOR</code> and redirected output also turn them off</td></tr>
<tr><td><code>--version</code>, <code>-h</code></td><td>Version; help for any command</td></tr>
</table>

<h2>Exit codes</h2>
<table>
<tr><th>Code</th><th>Meaning</th></tr>
<tr><td>0</td><td>Success</td></tr>
<tr><td>1</td><td>Failure: a script error, a problem found by <code>plan check</code> or <code>verify</code>, a refused action, bad configuration, or a command-line usage error</td></tr>
<tr><td>3</td><td><code>status --exit-code</code>: not up to date; <code>diff-schema --exit-code</code>: schemas differ</td></tr>
</table>

<h2>Environment variables</h2>
<table>
<tr><th>Variable</th><th>Meaning</th></tr>
<tr><td><code>TREK_ENV</code></td><td>Default environment</td></tr>
<tr><td><code>TREK_AUTHOR</code></td><td>Author written by <code>trek add</code> (default: OS user)</td></tr>
<tr><td><code>TREK_HOME</code></td><td>Where saved sign-ins live (default <code>~/.trek</code>)</td></tr>
<tr><td><code>NO_COLOR</code></td><td>Disable colors</td></tr>
</table>

<h2>Confirmation</h2>
<p>Revert, rebase, repair, baseline and destructive provisioning ask for confirmation. In a protected environment, so does deploy, and you must type the environment name. Non-interactive runs (redirected input, <code>--json</code>) fail instead of hanging unless you pass <code>--yes</code>.</p>

<h2>JSON output</h2>
{sh('''trek status -e prod --json | jq '.certified, .databaseHead'
trek log --json -n 20''')}
""")


def ci_cd():
    return doc("docs/ci-cd/", "CI/CD", "Checks on every pull request, gated deploys, no stored secrets.", f"""
<h2>On every pull request</h2>
{sh('''trek plan check -C db''')}
<p>Needs no database. Fails on plan problems, missing folders or reverts, lint errors, and variables missing in any environment.</p>

<h2>On merge and release</h2>
{sh('''trek deploy -C db -e integration --json
trek deploy -C db -e qa --json
trek deploy -C db -e staging --json
trek deploy -C db -e prod --yes --json     # --yes: protected environment, no prompt in CI
trek verify -C db -e prod''')}
<p>One deploy per stage, whatever your stages are called and however many there are: environment names are yours to choose ({link("docs/environments/#names", "Environments")}). Two pipelines cannot interleave: the second waits for the deploy lock. Use <code>--script review.sql</code> to attach the exact SQL to an approval step, then <code>deploy</code> after approval.</p>

<h2>Build once, deploy the same bundle everywhere</h2>
{sh('''trek bundle create -C db -o db-bundle.zip          # build stage: publish as an artifact
trek --bundle db-bundle.zip deploy -e qa --json      # each release stage: qa, staging, ...
trek --bundle db-bundle.zip deploy -e staging --json
trek --bundle db-bundle.zip deploy -e prod --yes --json''')}
<p>A {link("docs/bundles/", "bundle")} freezes the plan and scripts at build time, and every stage checks its hashes before running anything, so production gets exactly what every earlier stage got.</p>

<h2>Identity without secrets</h2>
<table>
<tr><th>Runner</th><th>Use</th></tr>
<tr><td>GitHub Actions</td><td><code>azure/login</code> with OIDC, then <code>entraAzureCli</code>; or <code>entraWorkloadIdentity</code></td></tr>
<tr><td>Azure Pipelines</td><td><code>entraAzurePipelines</code> with a workload-identity service connection, or <code>entraAzureCli</code> inside an AzureCLI task</td></tr>
<tr><td>Azure-hosted agents, VMs, Container Apps</td><td><code>entraManagedIdentity</code></td></tr>
<tr><td>Anything else</td><td><code>entraServicePrincipalCertificate</code> or <code>entraEnvironment</code> with secrets from your secret store</td></tr>
</table>
<p>Complete GitHub Actions and Azure Pipelines files are on the {link("examples/#github-actions", "Examples")} page.</p>

<h2>Pin the tool version</h2>
{sh(f'''dotnet tool install --global Badger.Trek --version {VERSION}''')}

<h2>Containers</h2>
{code(f'''FROM mcr.microsoft.com/dotnet/runtime-deps:10.0
ADD https://lonebadgerdownloads.blob.core.windows.net/badger-trek/v{VERSION}/badger-trek-{VERSION}-linux-x64.tar.gz /tmp/trek.tgz
RUN tar -xzf /tmp/trek.tgz -C /usr/local/bin trek && rm /tmp/trek.tgz
COPY db /db
ENTRYPOINT ["trek", "-C", "/db"]''', "", "Dockerfile")}

<h2 id="up-to-date">Is this database up to date?</h2>
{sh('''trek status -C db -e prod --exit-code      # exit code 3 when changes are pending or history differs
trek status -C db -e prod --json            # upToDate, certified, databaseHead, planHead, changes''')}
<p>An application can make the same check at start-up without trek. Record the plan head when you build (<code>planHead</code> in the output of <code>trek plan check --json</code>, which needs no database), and compare it with the chain id of the last change the database has:</p>
{sql('''-- SQL Server
SELECT TOP (1) chain_id FROM trek.changes ORDER BY sequence DESC;
-- PostgreSQL
SELECT chain_id FROM trek.changes ORDER BY sequence DESC LIMIT 1;
-- SQLite
SELECT chain_id FROM trek_changes ORDER BY sequence DESC LIMIT 1;''')}
<p>Equal chain ids mean the database has exactly the build's changes, in order. <code>sequence</code> and <code>chain_id</code> are part of the documented {link("docs/journal/", "journal")}: a change to its layout raises <code>state_version</code> in the meta table.</p>

<h2 id="test-databases">Fast test databases</h2>
<p>Deploying for every test is slower than it needs to be (most of it is starting the process). Deploy once into a template database per test run, then copy the template for each test:</p>
<table>
<tr><th>Database</th><th>Copy the template</th></tr>
<tr><td>SQL Server</td><td><code>BACKUP DATABASE app_template TO DISK = '...'</code> once, then <code>RESTORE DATABASE app_test_1 FROM DISK = '...' WITH MOVE ...</code> per test (about half a second for a small schema)</td></tr>
<tr><td>PostgreSQL</td><td><code>CREATE DATABASE app_test_1 TEMPLATE app_template</code></td></tr>
<tr><td>SQLite</td><td>Copy the file</td></tr>
</table>
<p>A copy keeps the journal, so <code>trek status</code> and <code>trek verify</code> work on it like on the template. Run <code>trek deploy</code> against the template whenever the plan head changes.</p>

<h2>Applications that migrate themselves</h2>
<p>The engine is also a .NET library; see {link("docs/extending/", "Library and providers")}.</p>
""")


def bundles():
    return doc("docs/bundles/", "Bundles", "One hash-verified file with everything a deploy needs, built once and deployed everywhere.", f"""
{sh('''trek bundle create                    # writes trek-bundle-<plan head>.zip
trek bundle create -o release-1.4.zip --no-config
trek bundle verify release-1.4.zip
trek --bundle release-1.4.zip status -e prod
trek --bundle release-1.4.zip deploy -e prod''')}

<h2>What is in a bundle</h2>
<p>A zip file with <code>trek.plan</code>, the folders of every planned change, <code>repeatable/</code>, the environment scripts under <code>environments/</code>, <code>trek.yaml</code> (unless <code>--no-config</code>) and a manifest, <code>trek-bundle.json</code>, listing each file's SHA-256, the provider, the plan head and a content hash that identifies the bundle.</p>
<p>Text is stored normalized (no byte-order mark, LF line endings) and entries are sorted with fixed timestamps, so the same commit produces a byte-identical bundle on Windows, macOS and Linux. A project with problems (<code>trek plan check</code> errors) cannot be bundled.</p>

<h2>Running from a bundle</h2>
<p><code>--bundle &lt;file&gt;</code> works with every command that reads the project: <code>status</code>, <code>deploy</code>, <code>revert</code>, <code>rebase</code>, <code>verify</code>, <code>repair</code>, <code>diff-schema</code>, <code>render</code>, <code>vars</code>, <code>plan check</code> and <code>plan show</code>. Before anything runs, trek checks:</p>
<ul>
  <li>every file matches its hash, none is missing and none was added;</li>
  <li>the manifest's content hash matches its file list;</li>
  <li>the plan head computed from the extracted scripts equals the one in the manifest.</li>
</ul>
<p>Any mismatch stops the run and names the files. The bundle is extracted to a temporary folder that is deleted on exit. Commands that write project files (<code>add</code>, <code>tag</code>, <code>rework</code>, <code>init</code>) refuse <code>--bundle</code>.</p>

<h2>Configuration</h2>
<p>When the bundle includes <code>trek.yaml</code>, it is used, so the environments are frozen with the scripts. Secrets are never stored: keep them as <code>${{env:NAME}}</code> or <code>${{file:path}}</code> references, which resolve on the machine that deploys (relative paths from <code>--project</code>). Bundle with <code>--no-config</code> to read <code>trek.yaml</code> from <code>--project</code> at deploy time instead.</p>
""")


def drift():
    return doc("docs/drift/", "Schema drift", "Find out what changed outside trek, or how two databases differ.", f"""
<p>After every deploy and revert, trek records a canonical dump of the schema and its fingerprint. <code>trek verify</code> reports when the live fingerprint no longer matches. <code>trek diff-schema</code> shows what changed.</p>

<h2>What changed since the last deploy</h2>
{sh('''trek diff-schema -e prod''')}
{code('''-              prod as recorded 2026-11-03 20:15Z
+              prod live
+ column dbo.Customer.Phone
+ column dbo.Hotfix.Id
~ module dbo.vCustomerOrders
    ...
    -   SELECT c.Id, c.Name, c.Email
    +   SELECT c.Id, c.Name, c.Email, c.Phone
    ...
+ object dbo.Hotfix
3 added, 0 removed, 1 changed.''')}
<p><code>+</code> exists only live, <code>-</code> was removed, <code>~</code> changed (with a line diff for views, procedures, functions and triggers). Then undo the change, or capture it as a new change so every environment gets it.</p>

<h2>Two environments</h2>
{sh('''trek diff-schema -e test --against prod
trek diff-schema -e test --against prod --exit-code --json   # exit 3 when they differ''')}
<p>Compares two live databases: <code>-</code> is only in the first, <code>+</code> only in the second. Add <code>--script file.sql</code> to get SQL for that database that turns the first into the second (see {link("docs/generating/", "Generating changes")}). Each environment uses its own connection, sign-in and fingerprint settings, so if only one of them sets <code>schemaFingerprint.partitionBoundaries: ignore</code>, partition functions and schemes show as changed.</p>

<h2 id="scope">Several projects in one database</h2>
<p>When several projects deploy to one database, each with its own <code>trek.yaml</code>, every project's fingerprint would cover the others' objects, and each deploy would look like drift to the rest. Give each project its own <code>stateSchema</code> and a <code>scope</code>:</p>
{code('''provider: sqlserver
scope:                                # every environment; an environment's own scope: merges over it
  include: [billing, dbo.Billing_*]   # nothing listed = everything
  exclude: [billing.Import_*]
environments:
  prod:
    stateSchema: trek_billing''', "trek.yaml")}
<p>Patterns match object names as <code>trek diff-schema</code> prints them, without the kind: <code>billing.Invoice</code> for a table, <code>billing.Invoice.Total</code> for a column (MySQL, MariaDB and Oracle names have no schema; SQLite names start with <code>main.</code>). Case is ignored; <code>*</code> is any run of characters and <code>?</code> is one. A pattern also covers everything under the name it matches:</p>
<table>
<tr><th>Pattern</th><th>Covers</th></tr>
<tr><td><code>billing</code></td><td>Schema <code>billing</code> and every object in it</td></tr>
<tr><td><code>app.Order</code></td><td>Table <code>app.Order</code> with its columns, indexes and constraints</td></tr>
<tr><td><code>app.Order*</code></td><td>Every object in <code>app</code> whose name starts with Order, for projects that share a schema</td></tr>
<tr><td><code>billing_*</code></td><td>Tables with that prefix on MySQL, MariaDB and Oracle (SQLite: <code>main.billing_*</code>)</td></tr>
</table>
<p><code>trek verify</code>, <code>trek diff-schema</code> and {link("docs/generating/", "generated changes")} then see only what is in scope. Deploy and revert run your scripts as written; scope does not stop a script from touching other objects. Objects that belong to no schema (partition functions and schemes, PostgreSQL extensions, casts and publications) are matched by their bare name, so an <code>include</code> list leaves them out unless it names them. A partition scheme or function that a table in scope uses is still scripted with it.</p>
<p>After you add or change <code>scope</code>, run <code>trek deploy</code> once in each environment: it records the fingerprint under the new scope even when nothing is pending. Until then <code>trek verify</code> warns that drift cannot be checked instead of reporting it. trek also warns when nothing in the database matches the scope, which usually means a mistyped pattern.</p>

<h2>What is compared</h2>
<p>Every database's fingerprint covers its tables, columns, keys, indexes, constraints, views, routines, triggers and sequences, read from its own catalog, and leaves out what differs between servers for the same schema (generated names, the database's own name). Each database's page lists exactly what it covers: {link("docs/postgresql/", "PostgreSQL")}, {link("docs/mysql/#journal", "MySQL")}, {link("docs/mariadb/", "MariaDB")}, {link("docs/oracle/#journal", "Oracle")}, {link("docs/sqlite/", "SQLite")}.</p>
<p>On SQL Server and Azure SQL: schemas, tables and table types with their columns (type, nullability, identity, collation, computed and default definitions, encryption, period columns), indexes, foreign keys, check constraints, views, procedures, functions, triggers, user types, sequences, synonyms, system versioning (period, history table, retention) and partitioning (functions, boundaries, schemes, and the scheme and column of each partitioned table and index). The trek journal schema is excluded. Names SQL Server generates for unnamed constraints differ on every server, so they are compared as <code>&lt;system&gt;</code>; whitespace around a view, procedure, function or trigger definition and how its CREATE was written (which depend on the tool that sent it) are ignored; columns are compared by position, not by SQL Server's internal column id; Always Encrypted columns compare by key name, never key material, so environments with different keys still match.</p>
""")


def baseline():
    return doc("docs/baseline/", "Existing databases", "Adopting a database that is already in production.", f"""
<p>When a database already has its schema, you do not want to run your initial changes against it. Baseline records them as applied without executing them.</p>
<ol>
  <li>Script the current schema as your first change(s), e.g. with SSMS, SqlPackage or Badger SQL. Keep them as the real history for new environments.</li>
  <li>Tag that point: <code>trek tag baseline</code>.</li>
  <li>For each existing database: <code>trek baseline --to @baseline -e prod</code>.</li>
  <li>From here on, add changes normally. New, empty databases run the full plan, including the initial changes.</li>
</ol>
{sh('''trek add initial-schema --irreversible     # paste the scripted schema into deploy.sql
trek tag baseline
trek baseline --to @baseline -e prod
trek status -e prod                          # initial-schema shown as (baseline)''')}
<p>Baseline only works on a database with no deployed changes, takes the deploy lock, records the environment, and writes a schema fingerprint so later drift is detected.</p>

<h2>Coming from Flyway, DbUp, EF Core or grate</h2>
<p>For Flyway, DbUp, Entity Framework Core, grate, RoundhousE, Sqitch and SQL projects (SSDT), <code>trek import</code> does the conversion and <code>trek baseline --from</code> reads each database's history for you; see {link("docs/importing/", "Moving from other tools")}. For anything else:</p>
<ul>
  <li>Convert your versioned scripts into changes (one folder each) in their existing order, or collapse history into one <code>initial-schema</code> change.</li>
  <li>Write revert scripts for the changes you might want to undo; mark the rest <code>!irreversible</code>.</li>
  <li>Move repeatable/"anytime" scripts into <code>repeatable/</code>.</li>
  <li>Replace placeholders such as <code>${{name}}</code> (Flyway) with <code>{{name}}</code> or keep <code>$(name)</code>.</li>
  <li>Baseline each existing database. The old tool's history table can stay; trek uses its own <code>trek</code> schema.</li>
</ul>
""")


def importing():
    return doc("docs/importing/", "Moving from other tools", "Convert a Flyway, DbUp, Entity Framework Core, grate (or RoundhousE), Sqitch or SQL Server Database Project (SSDT), then adopt the databases it already manages without running anything.", f"""
{sh('''trek import flyway ./flyway-project -C db --dry-run   # see what it would do
trek import flyway ./flyway-project -C db             # write a new trek project in db/
trek plan check -C db
trek baseline --from flyway -C db -e prod             # once per existing database
trek deploy -C db -e prod                             # from now on''')}
<p>Import writes a new project (it refuses a folder that already has one) and changes no database. Baseline reads the old tool's journal table in each database, records the changes it already ran, and runs nothing; the old journal table stays until you drop it. It also records the repeatables the database already has with the same definition (on SQL Server), so the first deploy re-applies only the ones that differ. New, empty databases just run <code>trek deploy</code>.</p>
<table>
<tr><th>From</th><th>Import</th><th>Adopt existing databases</th></tr>
<tr><td>{link("docs/importing/#flyway", "Flyway")}</td><td><code>trek import flyway</code></td><td><code>trek baseline --from flyway</code> (checksums checked)</td></tr>
<tr><td>{link("docs/importing/#dbup", "DbUp")}</td><td><code>trek import dbup</code></td><td><code>trek baseline --from dbup</code></td></tr>
<tr><td>{link("docs/importing/#ef", "Entity Framework Core")}</td><td><code>trek import ef</code></td><td><code>trek baseline --from ef</code></td></tr>
<tr><td>{link("docs/importing/#grate", "grate, RoundhousE")}</td><td><code>trek import grate</code></td><td><code>trek baseline --from grate</code> or <code>--from roundhouse</code> (hashes checked)</td></tr>
<tr><td>{link("docs/importing/#sqitch", "Sqitch")}</td><td><code>trek import sqitch</code></td><td>PostgreSQL and Oracle: <code>trek baseline --from sqitch</code> (script hashes checked). Other engines: <code>trek baseline --to &lt;change&gt;</code></td></tr>
<tr><td>{link("docs/importing/#sqlproj", "SQL projects (SSDT)")}</td><td><code>trek import sqlproj</code></td><td><code>trek baseline --from sqlproj</code> (tables and module definitions checked)</td></tr>
</table>
<p>Imports target SQL Server unless you pass <code>--provider postgresql</code>, <code>--provider oracle</code> or <code>--provider sqlite</code>; EF Core migrations take the provider their SQL was written for, Sqitch projects for PostgreSQL (<code>engine = pg</code>), Oracle or SQLite become projects for that provider on their own, and Flyway's <code>jdbc:postgresql</code>, <code>jdbc:oracle</code> and <code>jdbc:sqlite</code> URLs become environments for it.</p>
<p>On Oracle, the other tools keep their journals in the login's schema, as trek does: baseline reads them there unless <code>--journal</code> names another schema. Flyway's and EF's tables have quoted names and are used as written (<code>flyway_schema_history</code>, <code>__EFMigrationsHistory</code>); a schema in <code>--journal</code>, and Sqitch's table (<code>CHANGES</code>), are upper-cased unless you quote them.</p>
<p>Every import marks changes <code>!notx</code> when their scripts contain statements SQL Server refuses inside a transaction (the other tools often run without one), and lists everything it could not carry over.</p>

<h2 id="flyway">Flyway</h2>
<p>Point the import at the folder you run Flyway from. It reads <code>flyway.toml</code> or <code>flyway.conf</code> (also in <code>conf/</code>, or pass <code>--config</code>), takes migrations from <code>flyway.locations</code> (or <code>sql/</code>, <code>src/main/resources/db/migration</code>, or <code>--location</code>), and honours custom prefixes, separators, suffixes and placeholder syntax.</p>
<table>
<tr><th>Flyway</th><th>trek</th></tr>
<tr><td><code>V1.2__Add_email.sql</code></td><td>Change <code>add-email</code>, in version order (1.10 after 1.9). The plan note <code>flyway V1.2 checksum …</code> links it to Flyway's history. Repeated descriptions get the version appended.</td></tr>
<tr><td><code>U1.2__Add_email.sql</code> (undo)</td><td>The change's <code>revert.sql</code>. Changes without one are <code>!irreversible</code>.</td></tr>
<tr><td><code>R__Customer_view.sql</code></td><td><code>repeatable/Customer_view.sql</code> (same order: by description)</td></tr>
<tr><td><code>V2__x.sql.conf</code> with <code>executeInTransaction=false</code></td><td><code>!notx</code></td></tr>
<tr><td><code>${{name}}</code> placeholders</td><td><code>{{name}}</code> variables. Values from <code>[flyway.placeholders]</code> go under <code>variables:</code>; values from <code>[environments.x.flyway.placeholders]</code> go to that environment. Names trek reserves (such as <code>env</code>) become <code>{{flyway.env}}</code>.</td></tr>
<tr><td><code>${{flyway:database}}</code>, <code>${{flyway:environment}}</code></td><td><code>{{db}}</code>, <code>{{env}}</code></td></tr>
<tr><td><code>${{flyway:defaultSchema}}</code>, <code>${{flyway:user}}</code>, <code>${{flyway:table}}</code></td><td><code>{{flyway.defaultSchema}}</code>, <code>{{flyway.user}}</code>, <code>{{flyway.table}}</code>, with values from the configuration</td></tr>
<tr><td><code>${{flyway:timestamp}}</code>, <code>${{flyway:filename}}</code></td><td><code>{{deploy.utc}}</code> (ISO 8601 UTC), <code>{{change}}</code> (the change name)</td></tr>
<tr><td><code>flyway.url</code>, <code>[environments.x]</code></td><td>Environments: host, port, instance, database, Windows or Entra authentication, TLS and the JDBC settings SqlClient shares. For <code>jdbc:oracle:thin:@</code>: host, port and service name (EZConnect, <code>tcps://</code>, <code>host:port:SID</code>), or a descriptor or TNS alias as the connection string, with <code>TNS_ADMIN</code> and <code>wallet_location</code> as ODP.NET settings. Passwords are never copied: <code>${{env.DB_PASSWORD}}</code> becomes <code>${{env:DB_PASSWORD}}</code>, and a literal password becomes a reference to <code>FLYWAY_PASSWORD</code>.</td></tr>
<tr><td>Callbacks (<code>afterMigrate.sql</code> …), baseline migrations (<code>B…</code>), Java migrations</td><td>Not imported; listed in the output</td></tr>
</table>

<h3>Baseline from Flyway's history</h3>
{sh('''trek baseline --from flyway -e prod                         # reads dbo.flyway_schema_history
trek baseline --from flyway -e prod --journal app.flyway_history''')}
<p>Applied, undone and baselined versions are taken from the history in order. Baseline refuses, and says why, when:</p>
<ul>
  <li>a version Flyway applied has no change in the plan;</li>
  <li>a change before the last applied one was never applied (Flyway's <code>outOfOrder</code>);</li>
  <li>Flyway's recorded checksum differs from the imported script, meaning the database ran a different version of it. trek computes checksums exactly as Flyway does; <code>--skip-checksums</code> turns the check off.</li>
</ul>
<p>Repeatable scripts whose latest run in Flyway's history has the checksum of the same script rendered for this environment are recorded too, so the first deploy only runs the ones that differ.</p>

<h2 id="dbup">DbUp</h2>
{sh('''trek import dbup ./src/App.Database/Scripts -C db --var schemaName=app --run-always "Always/**"
trek baseline --from dbup -C db -e prod                    # reads dbo.SchemaVersions (Oracle: SCHEMAVERSIONS)''')}
<p>DbUp's scripts and options live in code, so tell the import what the code does:</p>
<table>
<tr><th>DbUp</th><th>trek import</th></tr>
<tr><td>Scripts embedded as resources (<code>WithScriptsEmbeddedInAssembly</code>)</td><td>Default: script names are the folder path joined with dots (<code>Orders.Script0003.sql</code>), and the order is DbUp's: ordinal by name. Baseline matches them to the full resource names in the journal.</td></tr>
<tr><td><code>WithScriptsFromFileSystem</code></td><td><code>--file-names</code>: names are the file names</td></tr>
<tr><td><code>ScriptType.RunAlways</code> scripts</td><td><code>--run-always "glob"</code>: imported as repeatables, which run when they change rather than on every deploy</td></tr>
<tr><td><code>$name$</code> variables, <code>WithVariable("name", value)</code></td><td><code>{{name}}</code> variables; pass the values with <code>--var name=value</code>, or add them to <code>trek.yaml</code> afterwards (<code>plan check</code> fails until every variable has a value). <code>--no-variables</code> if the code calls <code>WithVariablesDisabled()</code>.</td></tr>
</table>
<p>DbUp has no down scripts, so every change is <code>!irreversible</code>. DbUp runs without a transaction unless configured to; trek runs each change in one, and <code>trek plan check</code> lists any statement that needs <code>!notx</code>.</p>
<p>On Oracle (<code>--provider oracle</code>, for dbup-oracle projects), baseline reads <code>SCHEMAVERSIONS</code> in the environment's schema; pass <code>--journal SCHEMA.TABLE</code> if the code calls <code>JournalToOracleTable</code>. trek splits scripts the SQL*Plus way, so a PL/SQL block needs a <code>/</code> line after it, as with DbUp's default <code>/</code> delimiter.</p>

<h2 id="ef">Entity Framework Core</h2>
{sh('''trek import ef ./src/Shop.Data -C db                    # runs dotnet ef in that project
trek import ef up.sql --down down.sql -C db              # or from scripts you wrote
trek baseline --from ef -C db -e prod                    # reads dbo.__EFMigrationsHistory''')}
<p>EF Core migrations are C#, so the import works from the SQL EF generates from them. Point it at the project that holds the migrations, and trek runs <code>dotnet ef migrations script</code> twice: once for every migration's <code>Up()</code>, and once from the last migration back to the start for every <code>Down()</code>. That builds the project, and needs the <code>dotnet-ef</code> tool and <code>Microsoft.EntityFrameworkCore.Design</code> in the project; pass <code>--context</code> when it has several DbContexts and <code>--startup-project</code> when another project configures it. To work from scripts instead, write them yourself (without <code>--idempotent</code>):</p>
{sh('''dotnet ef migrations script -o up.sql
dotnet ef migrations script <LastMigration> 0 -o down.sql''')}
<table>
<tr><th>EF Core</th><th>trek</th></tr>
<tr><td>Migration <code>20261120131340_AddBlogUrl</code></td><td>Change <code>add-blog-url</code>, in migration order, planned at the migration's timestamp. The plan note <code>ef 20261120131340_AddBlogUrl</code> links it to <code>__EFMigrationsHistory</code>.</td></tr>
<tr><td><code>Up()</code> as SQL</td><td><code>deploy.sql</code>, without EF's <code>BEGIN TRANSACTION</code>/<code>COMMIT</code> (trek runs each change in its own transaction) and without the <code>__EFMigrationsHistory</code> table and rows</td></tr>
<tr><td><code>Down()</code> as SQL</td><td><code>revert.sql</code>. Without a down script, changes are <code>!irreversible</code>.</td></tr>
<tr><td>SQLite table rebuilds (<code>PRAGMA foreign_keys = 0</code> between EF's transactions)</td><td><code>!notx</code>, since the pragma does nothing inside a transaction</td></tr>
<tr><td>Provider</td><td>From the SQL: SQL Server, PostgreSQL (Npgsql), Oracle (Oracle.EntityFrameworkCore) or SQLite; <code>--provider</code> overrides it. Oracle's scripts end each statement with a <code>/</code> line and are kept that way.</td></tr>
</table>
<p>Tested with EF Core 10. Baseline reads <code>__EFMigrationsHistory</code> (in <code>dbo</code>, <code>public</code>, the Oracle environment's schema or the SQLite file; <code>--journal</code> for another schema or table) and refuses when a migration EF applied has no change in the plan, or one before the last applied migration was skipped. Leave the history table until the application no longer calls <code>Database.Migrate()</code>, and add new changes with <code>trek add</code> from then on: <code>trek add --from-diff</code> can write them from a database you changed with <code>dotnet ef database update</code>.</p>

<h2 id="grate">grate and RoundhousE</h2>
{sh('''trek import grate ./db -C trek-db --var AppRole=app_reader
trek baseline --from grate -C trek-db -e TEST                 # reads grate.ScriptsRun (Oracle: GRATE_SCRIPTSRUN)
trek baseline --from roundhouse -C trek-db -e TEST            # reads RoundhousE.ScriptsRun''')}
<p>Point the import at the folder you pass to grate as <code>--sqlfilesdirectory</code>. grate's folders run in a fixed order, and the import keeps it:</p>
<table>
<tr><th>grate</th><th>trek</th></tr>
<tr><td><code>up/</code> (run once)</td><td>One change per script, in grate's order (by path, ignoring case). The note <code>grate up/&lt;name&gt;</code> links it to <code>ScriptsRun</code>. grate has no down scripts, so changes are <code>!irreversible</code>.</td></tr>
<tr><td><code>runAfterCreateDatabase/</code>, <code>alterDatabase/</code></td><td>Changes at the start of the plan: they run once on each new database</td></tr>
<tr><td><code>runBeforeUp/</code>, <code>runFirstAfterUp/</code>, <code>functions/</code>, <code>views/</code>, <code>sprocs/</code>, <code>triggers/</code>, <code>indexes/</code>, <code>runAfterOtherAnyTimeScripts/</code> (anytime)</td><td>Repeatables under numbered folders that keep grate's folder order: <code>repeatable/06-functions/</code>, <code>07-views/</code>, <code>08-sprocs/</code> …</td></tr>
<tr><td><code>beforeMigration/</code>, <code>permissions/</code>, <code>afterMigration/</code>, <code>everytime.*</code> (every time)</td><td>Repeatables, which trek runs when they change rather than on every deploy</td></tr>
<tr><td><code>*.ENV.*</code> scripts</td><td><code>environments/&lt;name&gt;/</code> for each environment in the file name (the upper-case parts, or the names you pass with <code>--environment</code>); trek.yaml gets those environments</td></tr>
<tr><td><code>{{{{Token}}}}</code></td><td><code>{{Token}}</code> variables; values for <code>--ut</code> tokens come from <code>--var</code>. <code>{{{{DatabaseName}}}}</code>, <code>{{{{ServerName}}}}</code> and <code>{{{{EnvironmentName}}}}</code> become <code>{{db}}</code>, <code>{{db.host}}</code> and <code>{{env}}</code>; folder-name tokens get their values; connection strings are never written into scripts.</td></tr>
<tr><td><code>createDatabase/</code>, <code>dropDatabase/</code></td><td>Not imported: trek does not create databases</td></tr>
</table>
<p>Renamed folders: <code>--folder up=ddl</code>. If grate ran with <code>--ignoredirectorynames</code> or <code>--disabletokenreplacement</code>, pass <code>--ignore-directory-names</code> or <code>--no-tokens</code>.</p>
<p>grate records a hash of each script after replacing its tokens, so <code>baseline --from grate</code> renders every imported script with this environment's variables and compares: a mismatch means the database ran different text (or a token now has another value), and baseline stops. Repeatables and environment scripts grate already ran with the same text are recorded as applied, so they do not run again. <code>runAfterCreateDatabase/</code> scripts may be missing from the journal: grate only runs them for databases it created.</p>
<p>On Oracle (<code>--provider oracle</code>), grate keeps its tables in the login's schema with the schema name as a prefix, so baseline reads <code>GRATE_SCRIPTSRUN</code> there (<code>--journal APP_SCRIPTSRUN</code> if grate ran with <code>--schema app</code>), and generated changes leave grate's tables out. For RoundhousE on Oracle, pass the table with <code>--journal</code>.</p>

<h2 id="sqitch">Sqitch</h2>
{sh('''trek import sqitch ./flipr -C trek-db
trek import sqitch ./flipr -C trek-db --engine pg      # use that engine's settings from sqitch.conf''')}
<p>Sqitch is closest to trek: a plan of named changes with deploy, revert and verify scripts. The import reads <code>sqitch.conf</code> (top_dir, plan_file, deploy/revert/verify dirs, extension, per-engine overrides) and keeps the plan's order, dependencies, tags, planner and timestamp.</p>
<ul>
  <li>A reworked change (the same name again after a tag) becomes <code>&lt;name&gt;-v2</code>, <code>-v3</code> …; earlier versions take their scripts from <code>&lt;name&gt;@&lt;tag&gt;.sql</code>, as Sqitch keeps them. Dependencies such as <code>users@v1.0.0</code> point at the right version.</li>
  <li>Conflicts (<code>!change</code>) and dependencies on other Sqitch projects have no trek equivalent and are listed.</li>
  <li>Scripts that manage their own transaction (<code>BEGIN; … COMMIT;</code>, as Sqitch's templates do) are <code>!notx</code>. On Oracle, <code>BEGIN</code> starts a PL/SQL block and changes run without a transaction anyway, so nothing is marked.</li>
  <li>Scripts are copied as written. A Sqitch project for PostgreSQL or Oracle becomes a project for that provider (Oracle scripts are SQL*Plus scripts, which trek reads the same way; <code>&amp;name</code> substitutions need <code>{{name}}</code> variables instead); one for another engine needs its SQL translated for the provider you choose (<code>trek plan check</code> flags what does not parse).</li>
</ul>
{sh('''trek baseline --from sqitch -e prod      # reads sqitch.changes in the same PostgreSQL database''')}
<p>On PostgreSQL, baseline reads Sqitch's registry (<code>sqitch.changes</code>; on Oracle, <code>CHANGES</code> in the login's schema, or <code>--journal REGISTRY.CHANGES</code> when <code>engine.oracle.registry</code> names another), matches each deployed change by project, name and version (a reworked change is deployed once per version), and checks the SHA-1 Sqitch recorded for each deploy script against the imported one. Sqitch's registry schema stays until you drop it.</p>

<h2 id="sqlproj">From SQL projects (SSDT)</h2>
{sh('''trek import sqlproj ./Shop/Shop.sqlproj -C db --dry-run
trek import sqlproj ./Shop/Shop.sqlproj -C db
trek plan check -C db
trek baseline --from sqlproj -C db -e prod     # databases already published from the dacpac''')}
<p>A SQL project describes the database as it should be, and SSDT works out a script on each publish. trek needs ordered, reviewable steps, so the import gives every object its own piece and puts them in dependency order. It reads classic projects (<code>&lt;Build Include&gt;</code> items) and SDK-style <code>Microsoft.Build.Sql</code> projects (every <code>.sql</code> file except <code>None</code>, <code>Content</code> and <code>Build Remove</code> items, <code>bin/</code> and <code>obj/</code>). It parses the scripts with ScriptDom and needs no Visual Studio, MSBuild or dacpac, so it runs the same on Windows, macOS and Linux; item paths written with <code>\\</code> or in the wrong case still resolve.</p>
<table>
<tr><th>In the project</th><th>In trek</th></tr>
<tr><td>Schemas, tables, types, sequences, synonyms, users, roles, partition functions and schemes, XML schema collections; indexes and constraints in files of their own</td><td>One change each (<code>changes/create-&lt;schema&gt;-&lt;name&gt;/</code>, <code>create-type-…</code>, <code>create-schema-…</code>), with a generated <code>revert.sql</code> and <code>[requires]</code> on the changes it needs. Indexes, constraints, grants and extended properties in an object's file stay with that object.</td></tr>
<tr><td>Views, procedures, functions, triggers</td><td>Repeatables (<code>repeatable/views/dbo.vCustomer.sql</code> and so on) with <code>CREATE</code> turned into <code>CREATE OR ALTER</code>, and <code>-- trek:requires</code> for the repeatables they use (a view on a view, a function in a view).</td></tr>
<tr><td>A function or view a change needs (a computed column or check constraint uses it, it has an index, a <code>WITH SCHEMABINDING</code> object uses it)</td><td>A change instead: repeatables run after all changes, and CREATE OR ALTER would drop a view's indexes or fail on a schema-bound object. Edit it later with a new change.</td></tr>
<tr><td>Standalone <code>GRANT</code>, <code>ALTER ROLE … ADD MEMBER</code></td><td>Repeatables under <code>permissions/</code>: they are safe to run again.</td></tr>
<tr><td>Post-deployment script</td><td>A repeatable under <code>post-deploy/</code>, with <code>:r</code> includes inlined. SSDT ran it on every publish, so it is already safe to re-run; trek runs it whenever it changes. Move data for one environment only into <code>environments/&lt;name&gt;/</code>.</td></tr>
<tr><td>Pre-deployment script</td><td>Not imported, with a warning: trek has no step before the changes. Turn work that is still needed into a change.</td></tr>
<tr><td><code>SqlCmdVariable</code>s</td><td>Variables in <code>trek.yaml</code> with their default values; <code>$(Name)</code> keeps working and <code>$(DatabaseName)</code> becomes <code>$(db)</code>. Put values from publish profiles under each environment.</td></tr>
<tr><td>Database references</td><td><code>master</code> and <code>msdb</code> references are dropped. References to other databases are listed: their objects are not managed or ordered here. Same-database (composite) references are listed too; import those projects as well.</td></tr>
</table>
<p>Tables whose foreign keys reference each other cannot be created in any order, so the import moves one table's foreign keys into a later change, <code>add-foreign-keys-&lt;schema&gt;-&lt;table&gt;</code>, as SSDT's publish does. Other cycles keep project order and are reported. Procedures that call each other need no order: SQL Server resolves those names when they run.</p>
<p>Every change's note starts with <code>sqlproj &lt;file&gt;:</code>. For a database already published from the dacpac, <code>trek baseline --from sqlproj</code> checks that it has the project's tables, then records every imported change as applied. It also records the repeatables the database already has with exactly that definition, so the first deploy does not re-run them all; a view or procedure that differs (published from an older version, or edited by hand) is left out, and the next deploy applies it. The permission and post-deployment scripts are not recorded: the database may have been published with older versions of them, so the first deploy runs them once (SSDT ran them on every publish, so they are safe to run again). After that, stop publishing the dacpac to that database.</p>
<p>Reverting an imported project goes back as far as its tables and types, but not past a schema that still holds views, procedures or functions: those are repeatables, which a revert leaves in place. <code>trek revert --all</code> therefore stops at the first <code>create-schema-…</code> change; drop the repeatables' objects first if you really need an empty database.</p>
<h3>Environments at different versions</h3>
<p>A SQL project describes one state, but production is often behind staging, and staging behind development. Build the plan from the oldest environment forward, so each step is a change the older environments will deploy later:</p>
<ol>
  <li>Import the project at the release tag production runs, not the current branch. Baseline's table check only finds missing tables, not missing columns, so a newer project would pass it and be wrong.</li>
  <li>Baseline production, then confirm it matches the plan exactly: the dry run must report no schema differences.</li>
  <li>For each newer environment, oldest first: baseline it (<code>--from sqlproj</code> for the first, <code>--to</code> the previous environment's change after that), then capture what it has beyond the plan with <code>trek add &lt;name&gt; --from-diff</code>. The new change is recorded there as applied.</li>
</ol>
{sh('''git -C Shop worktree add ../Shop-prod release-1.4      # the project as production runs it
trek import sqlproj ../Shop-prod/Shop.sqlproj -C db
trek baseline --from sqlproj -C db -e prod
trek add check --from-diff --dry-run -C db -e prod      # must say: no schema differences

trek baseline --from sqlproj -C db -e staging
trek add release-1.5 --from-diff -C db -e staging       # staging's lead over prod, recorded there as applied

trek baseline --to release-1.5 -C db -e dev
trek add release-1.6 --from-diff -C db -e dev''')}
<p>Every baseline also records the repeatables whose definition in that database already matches the script, and lists the ones that differ. Those run on the next deploy (on SQL Server; other providers re-run them all). That makes the last step safe: the plan's views and procedures are production's versions, so update the repeatable files to the newest definitions, for example by importing the current project into a scratch folder and copying its <code>repeatable/</code> folder over. Each environment's next <code>trek deploy</code> then runs the changes it lacks and only the repeatables that differ from what it has.</p>
<p>Before relying on it:</p>
<ul>
  <li>Generated changes cover schema only. Data fixes an environment received (reference data, backfills) are not in them; add those as changes yourself.</li>
  <li>A renamed column or table can come through as a drop and an add. Review every generated change, and turn those into renames (<code>sp_rename</code>) before another environment deploys them.</li>
  <li>The environments must form a straight line: each has everything the older ones have. A hotfix made only in production shows up in staging's change as something to undo. Bring it into the newer environments first, or edit the generated change.</li>
  <li>Try the whole sequence on copies of the databases first, and compare each with <code>trek diff-schema --against</code> afterwards.</li>
</ul>

<h2>Text that must stay literal</h2>
<p>None of these tools expands <code>{{name}}</code> or <code>$(name)</code>, but trek does. The import escapes <code>{{name}}</code> to <code>{{{{name}}}}</code>, and if any script contains <code>$(name)</code> text it sets <code>preprocessor.sqlcmdSyntax: false</code> in <code>trek.yaml</code>.</p>

<h2>Before you baseline</h2>
<ul>
  <li>Write the reverts you want now: a change's hash includes its revert script, so adding one later means <code>trek repair</code> in every database.</li>
  <li>Review the generated environments and fill in what the output asks for (tenant ids, variables without values).</li>
  <li>Check the result: deploy the project to an empty database and compare it with one the old tool built, using <code>trek diff-schema -e new --against old</code>. Only the old tool's journal table should differ.</li>
  <li>Scripts the old tool ran every time (DbUp run-always, grate everytime folders, Flyway callbacks) now run only when they change. If one must run on every deploy, make it idempotent and keep it in a change you add per release, or run it from your pipeline.</li>
</ul>
""")


def sqlite():
    return doc("docs/sqlite/", "SQLite", "SQLite database files, with the SQLite engine built in: nothing else to install.", f"""
{sh('''trek init --provider sqlite
trek add create-product
trek deploy''')}
{yaml('''provider: sqlite
sqlite:
  minVersion: "3.26"                    # the oldest SQLite that opens these databases (default 3.26)
defaultEnvironment: local
environments:
  local:
    database: shop.db                   # relative to the folder you run trek in
  prod:
    database: /srv/shop/data/shop.db
    protected: true
    connectionProperties:               # any Microsoft.Data.Sqlite connection-string keyword
      Foreign Keys: true
      Default Timeout: 60''', "trek.yaml")}
<p><code>database</code> is the file. A relative path starts at the folder you run trek in, as with the <code>sqlite3</code> shell, and <code>~/</code> is your home folder. A file that does not exist yet is created. You can give <code>connectionString: Data Source=…</code> instead; <code>database</code> wins when both are set. <code>{{db}}</code> is the file name without its extension.</p>
<p>Everything else is the same as on the other providers: the plan, hash certification, revert from stored scripts, environments, variables, bundles, <code>diff-schema</code>, generated changes (<code>add --from-diff</code>, <code>diff-schema --script</code>), rework and repair, and imports.</p>

<h2>What does not apply</h2>
<p>SQLite has no server, so <code>host</code>, <code>port</code>, <code>user</code>, <code>password</code>, <code>authentication</code>, <code>tls</code> and <code>ssh</code> are errors in an SQLite environment. An in-memory database (<code>:memory:</code>, <code>Mode=Memory</code>) is refused too: it disappears when the connection closes, and the journal with it. Encrypted (SQLCipher) databases are not supported.</p>

<h2 id="versions">SQLite versions</h2>
<p>trek always runs the SQLite built into it, the same recent version on every machine. But your application opens the same file with the SQLite it was built with, and that is often years older: programs that use the system library get what the operating system ships, such as 3.26 on RHEL 8, 3.34 on RHEL 9, 3.37 on Ubuntu 22.04, 3.40 on Debian 12 and 3.45 on Ubuntu 24.04. Every SQLite 3 reads every SQLite 3 file, but an older engine rejects SQL it does not know, and a table that uses a newer feature (a <code>STRICT</code> table or a generated column) cannot be opened by an engine without it.</p>
<p><code>sqlite.minVersion</code> in <code>trek.yaml</code> is the oldest SQLite that opens your databases; the default is 3.26, the oldest trek supports. Write it in quotes (<code>"3.30"</code>): unquoted, YAML reads 3.30 as 3.3.</p>
<ul>
<li>Changes trek writes (<code>add --from-diff</code>, <code>diff-schema --script</code>) use only SQL that version understands. Below 3.35 a dropped column is a table rebuild rather than <code>ALTER TABLE … DROP COLUMN</code>.</li>
<li>Lint warns (<code>TREK008</code>) when a script uses SQL newer than <code>minVersion</code>: <code>NULLS FIRST/LAST</code> and <code>FILTER</code> (3.30), generated columns (3.31), <code>iif()</code> (3.32), <code>UPDATE … FROM</code> (3.33), <code>DROP COLUMN</code>, <code>RETURNING</code> and <code>MATERIALIZED</code> CTEs (3.35), <code>STRICT</code> tables (3.37), <code>-&gt;</code>/<code>-&gt;&gt;</code>, <code>unixepoch()</code> and <code>format()</code> (3.38), <code>RIGHT</code>/<code>FULL JOIN</code> and <code>IS DISTINCT FROM</code> (3.39), <code>unhex()</code> (3.41), <code>timediff()</code> and <code>octet_length()</code> (3.43), <code>concat()</code> and <code>string_agg()</code> (3.44), and JSONB functions (3.45).</li>
<li>If every program that opens the database has a newer SQLite (it bundles its own, as many drivers do), raise <code>minVersion</code> to match.</li>
</ul>
<p>trek's tests run against the SQLite of each of those distributions, from 3.26 up, as well as the built-in engine on Windows, macOS and Linux.</p>
<p>On Linux the built-in engine needs glibc 2.33 or later. On older systems (RHEL 8, Ubuntu 20.04, Debian 11) trek uses the system's <code>libsqlite3</code> instead, when it is 3.26 or later: install <code>sqlite-libs</code> or <code>libsqlite3-0</code> if it is missing. To use a particular library, set <code>TREK_SQLITE_LIBRARY</code> to its path. <code>trek doctor</code> shows which engine is in use.</p>

<h2>Statements and transactions</h2>
<p>trek splits scripts into statements the way the <code>sqlite3</code> shell does: at semicolons, except inside strings, quoted names, comments and <code>CREATE TRIGGER … BEGIN … END;</code> bodies. A change runs in one transaction (<code>BEGIN IMMEDIATE</code>), and SQLite's DDL is transactional, so a failure leaves nothing behind. Errors name the line of the statement that failed.</p>
<p><code>ALTER TABLE</code> only renames tables and columns, adds a column and (from SQLite 3.35) drops a simple one. For other table changes, rebuild the table (<code>trek add --from-diff</code> writes the rebuild for you). If other tables have foreign keys to the table you rebuild, switch foreign keys off for it, which only works outside a transaction:</p>
{sql('''PRAGMA foreign_keys = OFF;
BEGIN;
CREATE TABLE new_product (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price NUMERIC NOT NULL CHECK (price >= 0));
INSERT INTO new_product (id, name, price) SELECT id, name, price FROM product;
DROP TABLE product;
ALTER TABLE new_product RENAME TO product;
CREATE INDEX product_name_idx ON product (name);
COMMIT;
PRAGMA foreign_keys = ON;''', "changes/product-price-check/deploy.sql")}
{code('''product-price-check [create-product] !notx''', "", "trek.plan")}
<p>Repeatables: SQLite has no <code>CREATE OR REPLACE</code>, so write <code>DROP VIEW IF EXISTS v;</code> and then <code>CREATE VIEW v …</code> (and the same for triggers). A verify script selects from what must exist, for example <code>SELECT email FROM customer LIMIT 0;</code>: SQLite raises "no such column" when it is missing.</p>

<h2 id="linter">Linter</h2>
<table>
<tr><th>Code</th><th>Severity</th><th>Finding</th></tr>
<tr><td><code>TREK001</code></td><td>Error</td><td><code>VACUUM</code>, <code>ATTACH</code>, <code>DETACH</code>, <code>PRAGMA journal_mode</code> and <code>PRAGMA foreign_keys</code> (which does nothing inside a transaction) in a change that is not <code>!notx</code></td></tr>
<tr><td><code>TREK003</code></td><td>Error</td><td><code>BEGIN</code>, <code>COMMIT</code>, <code>END</code> or <code>ROLLBACK</code> in a transactional change: it would end trek's transaction. (<code>SAVEPOINT</code> and <code>ROLLBACK TO</code> are fine, and so is <code>BEGIN … END</code> in a trigger.)</td></tr>
<tr><td><code>TREK005</code></td><td>Error</td><td><code>sqlite3</code> shell dot-commands such as <code>.read</code>, <code>.mode</code> and <code>.import</code>: they are not SQL</td></tr>
<tr><td><code>TREK008</code></td><td>Warning</td><td>SQL that needs a newer SQLite than <code>sqlite.minVersion</code> (<a href="#versions">SQLite versions</a>)</td></tr>
</table>

<h2>Schema fingerprint</h2>
<p>The fingerprint covers tables (column by column, with their constraints, <code>WITHOUT ROWID</code> and <code>STRICT</code>), virtual tables, indexes, views and triggers. Definitions are compared as written, ignoring layout, comments and identifier quoting, so a column added with <code>ALTER TABLE</code> fingerprints the same as the same column written in <code>CREATE TABLE</code>. Left out: SQLite's own tables (<code>sqlite_*</code>), the shadow tables of virtual tables, and the trek journal.</p>

<h2>Journal and lock</h2>
<p>SQLite has no schemas, so the journal tables are prefixed instead: <code>trek_changes</code>, <code>trek_repeatables</code>, <code>trek_events</code>, <code>trek_meta</code> and <code>trek_schema_snapshots</code> (the prefix is <code>stateSchema</code>). SQLite's own locks last one transaction and a deploy is many, so trek holds an exclusive lock on a file next to the database, <code>shop.db.trek-lock</code>, for the whole run. The file stays after the run (deleting it could let two deployers lock different files); add <code>*.trek-lock</code> to <code>.gitignore</code>. The lock works between processes on one machine; it is not reliable on network file shares, where SQLite itself is not either.</p>
<p><code>trek doctor</code> shows the SQLite version, the file, the journal mode, the encoding and whether foreign keys are on. The SQLite built into trek enforces foreign keys unless the connection turns them off (<code>connectionProperties: {{ Foreign Keys: false }}</code>).</p>
""")


def mysql():
    return doc("docs/mysql/", "MySQL", "MySQL 8.4 and 9.7, the LTS releases, each tested on every build.", f"""
{sh('''trek init --provider mysql
trek add create-product
trek deploy''')}
{yaml('''provider: mysql
defaultEnvironment: local
environments:
  local:
    host: localhost
    port: 3306
    database: shop                      # trek deploys here and keeps its journal here (trek_* tables)
    authentication: password
    user: root
    password: ${env:TREK_LOCAL_PASSWORD}
    tls:
      mode: optional
  prod:
    host: shop-prod.mysql.database.azure.com
    database: shop
    authentication: entraDefault        # Azure Database for MySQL: an Entra token is the password
    user: shop-deployers                # the Entra user, group or managed identity the server knows
    tls:
      mode: strict
    connectionProperties:               # any MySqlConnector connection-string keyword
      Default Command Timeout: 120''', "trek.yaml")}
<p>The plan, hash certification, revert from stored scripts, environments, variables, repeatables, bundles, <code>verify</code>, <code>diff-schema</code> and generated changes (<code>add --from-diff</code>, <code>diff-schema --script</code>) work as on the other databases. <code>trek convert</code> moves a MySQL database to SQL Server, PostgreSQL or SQLite and back ({link('docs/converting/#mysql', 'Converting: MySQL')}). Imports from other tools are not available for MySQL yet.</p>

<h2 id="generating">Generating changes</h2>
<p><code>trek add &lt;name&gt; --from-diff</code> builds a shadow database from the plan on the same server (the environment's login needs the right to create and drop databases, or pass <code>--shadow-env</code>), compares it with your database, and writes the change. Tables are compared as <code>SHOW CREATE TABLE</code> prints them and changed with <code>ALTER TABLE</code>: columns are added in position, dropped, modified, moved, and renamed when a column disappears and one with exactly the same definition appears; indexes, checks and table options follow, and a new character set or collation uses <code>CONVERT TO</code> so the columns convert too. Foreign keys are dropped first and added after every table exists. Views, routines, triggers and events are dropped and created again, without <code>DEFINER</code> clauses and with a <code>DELIMITER</code> around bodies of several statements; the ones repeatable scripts create are left to them. Partitioning is reported, not scripted.</p>

<h2 id="transactions">No transactions for DDL</h2>
<p>MySQL commits each DDL statement as it runs (<code>CREATE</code>, <code>ALTER</code>, <code>DROP</code>), and it cannot be rolled back. So trek runs MySQL changes without a transaction: a change that fails part-way keeps the statements that already ran, and trek records the change only when all of it has run. Keep changes small (one table change each), make them safe to run again where you can (<code>CREATE TABLE IF NOT EXISTS</code>, <code>DROP ... IF EXISTS</code>), and give each a verify script. After a failure, fix the database by hand or with the change's revert, then deploy again.</p>

<h2 id="delimiter">Stored programs and DELIMITER</h2>
<p>trek splits scripts the way the <code>mysql</code> client does: a statement ends at <code>;</code>. A procedure, function, trigger or event whose body has several statements needs another delimiter around it, also as in the client; the <code>DELIMITER</code> lines are not sent to the server:</p>
{sql('''DELIMITER //
CREATE PROCEDURE add_order(IN amount DECIMAL(12,2))
BEGIN
  INSERT INTO orders (total) VALUES (amount);
  SELECT LAST_INSERT_ID() AS id;
END //
DELIMITER ;''')}
<p><code>trek plan check</code> reports a body that ends at its first <code>;</code> (TREK005), <code>USE</code> (TREK009: it would send the rest of the change, and trek's journal entry, to another database) and mysql client commands such as <code>source</code>. Repeatables are written with <code>CREATE OR REPLACE VIEW</code>, or <code>DROP PROCEDURE IF EXISTS</code> and then <code>CREATE</code>.</p>

<h2 id="journal">The journal</h2>
<p>In MySQL a schema is a database, and trek works in the environment's database: its journal is the tables <code>trek_meta</code>, <code>trek_changes</code>, <code>trek_repeatables</code>, <code>trek_events</code> and <code>trek_schema_snapshots</code> there (the prefix is <code>stateSchema</code>), so trek needs no right to create databases. The deploy lock is a MySQL named lock (<code>GET_LOCK</code>) per database. The schema fingerprint covers tables, columns, indexes, foreign keys, checks, views, routines, triggers and events, and leaves out the database's own name, which MySQL writes into stored definitions, so the same schema has the same fingerprint in every environment.</p>

<h2>Versions and services</h2>
<p>Every build runs the provider's tests against MySQL 8.4 and 9.7 (the official Docker images), the long-term-support releases that are still supported; <code>trek doctor</code> flags older releases and Innovation releases. Azure Database for MySQL, Amazon RDS and Aurora MySQL and Google Cloud SQL run standard MySQL and are expected to work, but have not been tested. trek connects with MySqlConnector: <code>connectionProperties</code> takes any of its connection-string keywords, and <code>tls.mode</code> maps to its <code>SslMode</code>. MariaDB is a provider of its own ({link("docs/mariadb/", "MariaDB")}): trek stops with a hint when a <code>mysql</code> environment turns out to be MariaDB, or the other way round.</p>
""")


def mariadb():
    return doc("docs/mariadb/", "MariaDB", "MariaDB 10.11, 11.4, 11.8 and 12.3, the LTS releases, each tested on every build.", f"""
{sh('''trek init --provider mariadb
trek add create-product
trek deploy''')}
{yaml('''provider: mariadb
defaultEnvironment: local
environments:
  local:
    host: localhost
    port: 3306
    database: shop                      # trek deploys here and keeps its journal here (trek_* tables)
    authentication: password
    user: root
    password: ${env:TREK_LOCAL_PASSWORD}
    tls:
      mode: optional''', "trek.yaml")}
<p>MariaDB began as a fork of MySQL and still shares its protocol, its <code>mysql</code>-client script conventions and most of its SQL, so trek's MariaDB provider is the MySQL provider in MariaDB mode: everything on the {link("docs/mysql/", "MySQL")} page applies, with the differences below. The plan, hash certification, revert from stored scripts, environments, variables, repeatables, bundles, <code>verify</code>, <code>diff-schema</code>, generated changes and <code>trek convert</code> work as on the other databases. Imports from other tools are not available for MariaDB yet.</p>

<h2 id="differences">Differences from MySQL</h2>
<table>
<tr><th>Topic</th><th>MariaDB</th></tr>
<tr><td>Transactions</td><td>As in MySQL, DDL commits as it runs: changes run without a transaction, and a change that fails part-way keeps what already ran. Keep changes small and give each a verify script.</td></tr>
<tr><td>Scripts</td><td>Split like the <code>mariadb</code> client (the same as <code>mysql</code>): statements end at <code>;</code>, stored program bodies go between <code>DELIMITER</code> lines. MariaDB's own syntax (<code>CREATE OR REPLACE</code> for procedures, functions and triggers, sequences, <code>RETURNING</code>, system-versioned tables) runs as written.</td></tr>
<tr><td>Fingerprint</td><td>Covers what it covers on MySQL, plus sequences. MariaDB has no functional indexes; ignored indexes count as invisible ones do on MySQL.</td></tr>
<tr><td>Sign-in</td><td>Passwords. Azure Database for MariaDB has been retired, so there is no Entra sign-in.</td></tr>
<tr><td>Converting</td><td>MariaDB converts to and from every other provider, MySQL included; see {link("docs/converting/#mariadb", "Converting: MariaDB")}.</td></tr>
</table>

<h2>Versions and services</h2>
<p>Every build runs the provider's tests against MariaDB 10.11, 11.4, 11.8 and 12.3 (the official Docker images), the long-term-support releases that are still supported; <code>trek doctor</code> flags older and short-term releases. Amazon RDS for MariaDB runs standard MariaDB and is expected to work, but has not been tested. trek connects with MySqlConnector: <code>connectionProperties</code> takes any of its connection-string keywords, and <code>tls.mode</code> maps to its <code>SslMode</code>.</p>
""")


def oracle():
    return doc("docs/oracle/", "Oracle", "Oracle Database 19c and 26ai, the long-term releases Oracle still supports.", f"""
{sh('''trek init --provider oracle
trek add create-product
trek deploy''')}
{yaml('''provider: oracle
defaultEnvironment: local
oracle:
  minVersion: 19                        # the oldest release the scripts must run on: 19 (19c) or 26 (26ai)
environments:
  local:
    host: localhost
    port: 1521
    database: FREEPDB1                  # the service name: a pluggable database
    authentication: password
    user: shop                          # trek deploys to this user's schema and keeps its journal there (TREK_* tables)
    password: ${env:TREK_LOCAL_PASSWORD}
    tls:
      mode: optional
  prod:
    host: db.example.com
    port: 1522
    database: SHOP_PROD
    authentication: password
    user: deployer
    password: ${env:TREK_PROD_PASSWORD}
    schema: SHOP                        # deploy to another schema than the login's own
    tls:
      mode: strict                      # TCPS, checking the server's name
    connectionProperties:               # any ODP.NET connection-string keyword
      Wallet_Location: /etc/oracle/wallet''', "trek.yaml")}
<p>The plan, hash certification, revert from stored scripts, environments, variables, repeatables, bundles, <code>verify</code>, <code>diff-schema</code> and generated changes (<code>add --from-diff</code>, <code>diff-schema --script</code>) work as on the other databases. <code>trek convert</code> moves an Oracle schema to SQL Server, PostgreSQL, MySQL, MariaDB or SQLite and back ({link('docs/converting/#oracle', 'Converting: Oracle')}). Flyway, DbUp, grate, Sqitch and EF Core projects import into Oracle projects, and <code>trek baseline --from</code> reads their journals in the environment's schema ({link('docs/importing/', 'Importing')}).</p>

<h2 id="connecting">Connecting</h2>
<p><code>host</code>, <code>port</code> and <code>database</code> (the service name, such as a pluggable database) build the connection, or <code>connectionString</code> takes an ODP.NET connection string whose <code>Data Source</code> is EZConnect (<code>host:port/service</code>), a TNS alias or a full descriptor. <code>tls.mode: mandatory</code> or <code>strict</code> connects over TCPS (strict also checks the server's name against its certificate); the certificates come from an Oracle wallet, named with <code>connectionProperties: Wallet_Location</code>, which is also how Autonomous Database connects. SSH tunnels work with <code>host</code> and <code>database</code>. Sign-in is by password.</p>
<p>trek deploys to the login's own schema, or to <code>schema</code>. Deploying to another schema needs the matching <code>ANY</code> privileges (<code>CREATE ANY TABLE</code>, <code>ALTER ANY TABLE</code>, <code>DROP ANY TABLE</code>, <code>SELECT</code>/<code>INSERT</code>/<code>UPDATE</code>/<code>DELETE ANY TABLE</code>, <code>LOCK ANY TABLE</code>, <code>CREATE ANY SEQUENCE</code>, <code>SELECT ANY SEQUENCE</code>, and <code>CREATE ANY</code> for each kind of object your changes create); trek sets the session's current schema, so unqualified names in scripts go there.</p>

<h2 id="generating">Generating changes</h2>
<p><code>trek add &lt;name&gt; --from-diff</code> builds a shadow schema from the plan, compares it with your schema, and writes the change. The shadow is a user created on the same server and dropped afterwards, so the environment's login needs <code>CREATE USER</code>, <code>DROP USER</code> and the right to grant the usual object privileges; a deploy login rarely has those, so point <code>--shadow-env</code> at an environment that does (a local Oracle Database Free container, signed in as <code>SYSTEM</code>, works well). Tables change with <code>ALTER TABLE</code>: columns are added (at the end: Oracle has no column positions), dropped, renamed when a column disappears and one with exactly the same definition appears, and modified (type, default, <code>NOT NULL</code>); constraints and indexes are dropped and added, comments set. Foreign keys are dropped first and added after every table exists, and dropped tables go with <code>CASCADE CONSTRAINTS PURGE</code>. Sequences change with <code>ALTER SEQUENCE</code> (where a sequence has got to is data, not schema). Views, synonyms and PL/SQL are created again with <code>CREATE OR REPLACE</code>, each PL/SQL object followed by its <code>/</code> line; the ones repeatable scripts create are left to them. Identity and virtual column changes, materialized views and partitioning are reported, not scripted.</p>

<h2 id="transactions">No transactions for DDL</h2>
<p>Oracle commits each DDL statement as it runs, so trek runs Oracle changes without a transaction: a change that fails part-way keeps the statements that already ran, and trek records the change only when all of it has run. Keep changes small (one table change each), and give each a verify script. After a failure, fix the database by hand or with the change's revert, then deploy again.</p>

<h2 id="scripts">Scripts: SQL*Plus rules</h2>
<p>trek splits scripts the way SQL*Plus and SQLcl do. A SQL statement ends at <code>;</code>. A PL/SQL block (<code>DECLARE</code>, <code>BEGIN</code>) or a stored program (<code>CREATE PROCEDURE</code>, <code>FUNCTION</code>, <code>PACKAGE</code>, <code>PACKAGE BODY</code>, <code>TRIGGER</code>, <code>TYPE</code>) keeps the semicolons inside it and ends at a line holding only <code>/</code>:</p>
{sql('''CREATE TABLE orders (id NUMBER(10) GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, total NUMBER(12,2) NOT NULL);

CREATE OR REPLACE PROCEDURE add_order(p_total IN NUMBER) AS
BEGIN
  INSERT INTO orders (total) VALUES (p_total);
END;
/''')}
<p>SQL*Plus commands that change only SQL*Plus itself (<code>PROMPT</code>, <code>REM</code>, <code>SET</code>, <code>SPOOL</code>, <code>WHENEVER</code> ...) are skipped, and <code>EXEC proc</code> runs as <code>BEGIN proc; END;</code>, so scripts written for SQL*Plus run as they are. <code>trek plan check</code> reports the commands trek cannot run (<code>@file</code>, <code>CONNECT</code>, <code>DEFINE</code>, <code>ACCEPT</code> ..., TREK005), a PL/SQL block followed by another statement without its <code>/</code> line (TREK005), and <code>ALTER SESSION SET CURRENT_SCHEMA</code> (TREK009). Use trek's <code>{{Name}}</code> variables instead of <code>&amp;substitution</code>: <code>&amp;</code> is sent as it is, so <code>'R&amp;D'</code> needs no <code>SET DEFINE OFF</code>.</p>
<p>A stored program that does not compile fails the deploy. Oracle creates it anyway, marked INVALID, and reports success, so after each <code>CREATE PROCEDURE</code>, <code>FUNCTION</code>, <code>PACKAGE</code>, <code>TRIGGER</code> or <code>TYPE</code> trek reads its errors (<code>ALL_ERRORS</code>) and stops with them, line by line, instead of going on with a broken object.</p>
<p><code>oracle.minVersion</code> in trek.yaml (default 19) is the oldest release the scripts must run on. While it is 19, lint warns about SQL only 26ai runs (TREK008): <code>IF [NOT] EXISTS</code>, <code>BOOLEAN</code> columns, <code>TRUE</code>/<code>FALSE</code> in SQL, <code>VECTOR</code>, domains, JSON relational duality views and annotations. Set it to 26 when every database is 26ai.</p>

<h2 id="journal">The journal and the lock</h2>
<p>trek keeps its journal in the deploy schema as the tables <code>TREK_META</code>, <code>TREK_CHANGES</code>, <code>TREK_REPEATABLES</code>, <code>TREK_EVENTS</code> and <code>TREK_SCHEMA_SNAPSHOTS</code> (the prefix is <code>stateSchema</code>), so it never needs the right to create users. The deploy lock is a row in <code>TREK_LOCK</code>, held by a second connection for the whole run: a lock held by the deploying connection would end at its first DDL statement, and <code>DBMS_LOCK</code> needs a grant few deploy logins have. The schema fingerprint covers tables, columns, identity options, constraints, indexes (expressions included), views, materialized views, sequences, synonyms, PL/SQL source, triggers and comments, from the <code>ALL_*</code> dictionary views. Names Oracle generates (<code>SYS_C</code> constraints and their indexes, identity sequences) and the schema's own name inside definitions are left out, so the same schema has the same fingerprint in every environment; so are current sequence values and the recycle bin.</p>

<h2>Versions and services</h2>
<p>trek supports Oracle Database 19c and 26ai (formerly 23ai), the long-term releases in Oracle's Premier Support. Every build runs the provider's tests against Oracle Database Free 26ai; 19c is covered by <code>oracle.minVersion</code> and checked by hand, since Oracle publishes no free 19c image. <code>trek doctor</code> flags innovation releases (21c) and releases past Premier Support. Autonomous Database and Oracle Base Database Service are expected to work, but have not been tested. trek connects with Oracle's ODP.NET managed driver, redistributed under Oracle's Free Distribution, Hosting, and Use terms (see THIRD-PARTY-NOTICES.md): <code>connectionProperties</code> takes any of its connection-string keywords.</p>
""")


def sqlserver():
    return doc("docs/sqlserver/", "SQL Server and Azure SQL", "SQL Server 2019 and later, Azure SQL Database and Managed Instance: batches, sign-in, the linter and SQL Server's own features.", f"""
{yaml('''provider: sqlserver               # the default for trek init

environments:
  local:
    host: localhost
    database: MyDatabase
    authentication: password
    user: sa
    password: ${env:TREK_LOCAL_PASSWORD}
    tls: { mode: optional }           # local development only

  prod:
    host: myapp-prod.database.windows.net
    database: MyDatabase
    authentication: entraManagedIdentity
    tls: { mode: strict }             # TDS 8.0
    protected: true''', "trek.yaml")}

<h2>Versions and services</h2>
<p>SQL Server 2019 and later on Windows, Linux and containers, LocalDB included, Azure SQL Database and Azure SQL Managed Instance. Every build runs the provider's tests against SQL Server 2019, 2022 and 2025. trek connects with Microsoft.Data.SqlClient, so nothing else is installed: no sqlcmd, no SqlPackage. LocalDB (Windows) works with <code>host: (localdb)\\MSSQLLocalDB</code> and <code>authentication: integrated</code>.</p>

<h2 id="batches">Batches</h2>
<p>Scripts are split into batches on lines that contain only <code>GO</code> (optionally <code>GO 5</code> to repeat, and a trailing <code>-- comment</code>), the way SSMS and sqlcmd do. <code>GO</code> inside comments (including nested <code>/* */</code>), strings and bracketed names is ignored. <code>$(name)</code> sqlcmd variables work ({link("docs/variables/", "Variables")}). A change runs in one transaction; messages from <code>PRINT</code> and low-severity <code>RAISERROR</code> appear with <code>-v</code>.</p>

<h2 id="linter">Linter</h2>
<p>Scripts are parsed with Microsoft's T-SQL parser before anything runs:</p>
<table>
<tr><th>Code</th><th>Severity</th><th>Finding</th></tr>
<tr><td><code>TREK001</code></td><td>Error</td><td>Statement cannot run in a transaction (ALTER/CREATE/DROP DATABASE, BACKUP, RESTORE, full-text catalog and index DDL, RECONFIGURE, resumable online index) and the change is not <code>!notx</code>.</td></tr>
<tr><td><code>TREK002</code></td><td>Error</td><td><code>USE</code>: trek deploys to the environment's database; switching databases inside a script breaks that.</td></tr>
<tr><td><code>TREK003</code></td><td>Warning</td><td>Explicit <code>BEGIN TRANSACTION</code> inside a transactional change. A <code>ROLLBACK</code> there would abort trek's transaction.</td></tr>
<tr><td><code>TREK004</code></td><td>Warning</td><td><code>SYSTEM_VERSIONING = OFF</code> for a table that the same script neither turns back on nor drops, so it would stop recording history.</td></tr>
<tr><td><code>TREK000</code></td><td>Warning</td><td>The script did not parse; lint skipped (SQL Server may still accept it).</td></tr>
</table>

<h2>Sign-in and connections</h2>
<p>SQL logins, Windows authentication and Kerberos, and every Microsoft Entra ID flow, MFA and managed identities included ({link("docs/authentication/", "Authentication")}). TLS up to TDS 8.0 (<code>tls.mode: strict</code>), any SqlClient keyword and SSH tunnels ({link("docs/connections/", "Connection settings")}).</p>

<h2>SQL Server's own features</h2>
<ul>
  <li>{link("docs/always-encrypted/", "Always Encrypted")}: column master keys and column encryption keys per environment, provisioned and rotated by trek.</li>
  <li>{link("docs/temporal-partitions/", "Temporal tables and partitions")}: system-versioned and partitioned tables in changes, reverts and fingerprints.</li>
  <li>{link("docs/generating/", "Generated changes")} and {link("docs/drift/", "drift detection")} cover schemas, tables, indexes, keys, views, procedures, functions, triggers, types, sequences, synonyms, temporal tables and partitioning.</li>
  <li>{link("docs/importing/#sqlproj", "SQL projects (SSDT)")} import into a trek project, and databases published from the dacpac are adopted without running anything.</li>
</ul>

<h2>Journal and lock</h2>
<p>The journal is in schema <code>trek</code> (<code>stateSchema</code>), created on the first deploy, so the login needs the right to create a schema then. The deploy lock is <code>sp_getapplock</code>, session-owned, which works on Azure SQL too.</p>
""")


def postgresql():
    return doc("docs/postgresql/", "PostgreSQL", "PostgreSQL 15 through 18, each tested on every build.", f"""
{sh('''trek init --provider postgresql
trek add create-product
trek deploy''')}
{yaml('''provider: postgresql
defaultEnvironment: local
environments:
  local:
    host: localhost
    port: 5432
    database: shop
    authentication: password
    user: postgres
    password: ${env:TREK_LOCAL_PASSWORD}
    tls:
      mode: optional
  prod:
    host: shop-prod.postgres.database.azure.com
    database: shop
    authentication: entraDefault        # an Entra token is the password
    user: shop-deployers                # the Entra user, group or managed identity the server knows
    tls:
      mode: strict
    connectionProperties:               # any Npgsql connection-string keyword
      Search Path: app,public
      Command Timeout: 120''', "trek.yaml")}
<p>Everything else is the same as on SQL Server: the plan, hash certification, revert from stored scripts, environments, variables, bundles, <code>diff-schema</code>, generated changes (<code>add --from-diff</code>, <code>diff-schema --script</code>), rework and repair, and imports.</p>

<h2>Versions and services</h2>
<p>Every build runs the provider's tests against PostgreSQL 15, 16, 17 and 18 (the official Docker images), the versions the PostgreSQL project still supports. Managed services that run standard PostgreSQL, such as Azure Database for PostgreSQL, Amazon RDS and Aurora PostgreSQL, Google Cloud SQL, Supabase and Neon, use the same protocol and catalog and are expected to work, but have not been tested yet. Databases that only speak PostgreSQL's protocol (CockroachDB, YugabyteDB, Redshift) are not supported: they lack advisory locks or parts of the catalog trek reads.</p>

<h2>Sign-in and TLS</h2>
<table>
<tr><th><code>authentication</code></th><th>PostgreSQL</th></tr>
<tr><td><code>password</code></td><td>User and password (SCRAM or MD5, whatever the server asks for)</td></tr>
<tr><td><code>integrated</code></td><td>Kerberos (GSSAPI); run <code>kinit</code> first on macOS and Linux</td></tr>
<tr><td><code>entraDefault</code>, <code>entraInteractive</code>, <code>entraManagedIdentity</code>, <code>entraWorkloadIdentity</code>, <code>entraAzureCli</code>, … </td><td>Azure Database for PostgreSQL: trek gets a token for <code>https://ossrdbms-aad.database.windows.net</code> and sends it as the password, following Azure's documented flow. <code>user</code> is required. (Not yet tested against a live Azure server.)</td></tr>
<tr><td>Client certificate</td><td><code>connectionProperties: {{ SSL Certificate: client.crt, SSL Key: client.key }}</code> alongside password or no password, as the server requires</td></tr>
</table>
<table>
<tr><th><code>tls.mode</code></th><th>Npgsql <code>SSL Mode</code></th></tr>
<tr><td><code>disabled</code></td><td>Disable</td></tr>
<tr><td><code>optional</code></td><td>Prefer</td></tr>
<tr><td><code>mandatory</code></td><td>Require (encrypted, certificate not checked); VerifyCA with <code>tls.serverCertificate</code></td></tr>
<tr><td><code>strict</code></td><td>VerifyFull (certificate and host name checked)</td></tr>
</table>
<p><code>tls.serverCertificate</code> is the CA certificate file to trust. SSH tunnels work as on SQL Server; with one, use <code>mandatory</code>, because the host name no longer matches the certificate.</p>
<p>For a primary with standbys, list the hosts in <code>connectionProperties</code> and let Npgsql pick the primary: <code>Host: pg1,pg2,pg3</code> and <code>Target Session Attributes: primary</code>. The <code>{{db.host}}</code> variable and SSH tunnels use the first host.</p>

<h2>Statements and transactions</h2>
<p>trek splits scripts into statements at semicolons, the way psql does: semicolons inside strings, quoted identifiers, comments and <code>$$</code> dollar-quoted bodies (functions, <code>DO</code> blocks) do not count. A change still runs in one transaction, and PostgreSQL's transactional DDL means a failure leaves nothing behind. Errors name the line of the statement that failed.</p>
<p>Statements PostgreSQL refuses in a transaction block need a <code>!notx</code> change, which runs each statement on its own:</p>
{sql('''CREATE INDEX CONCURRENTLY IF NOT EXISTS product_name_idx ON product (name);''', "changes/product-name-index/deploy.sql")}
{code('''product-name-index [create-product] !notx''', "", "trek.plan")}

<h2 id="psql">psql scripts</h2>
<p>Scripts written for psql (Sqitch's PostgreSQL scripts, <code>psql -f</code> files) run as they are. trek does not shell out to psql: it understands the parts of psql's syntax that change what a script does, and runs the SQL itself.</p>
<table>
<tr><th>psql</th><th>In trek</th></tr>
<tr><td><code>\\i file</code>, <code>\\include</code>, <code>\\ir file</code>, <code>\\include_relative</code></td><td>Included when the project loads (<code>\\i</code> relative to the project folder, <code>\\ir</code> relative to the script). The included text is part of the change: hashed, stored in the journal for revert, and packed into bundles. Files must be inside the project folder.</td></tr>
<tr><td><code>\\copy table from 'file.csv' with (format csv)</code></td><td>The file's rows are loaded with <code>COPY … FROM STDIN</code> and are part of the change, like an include</td></tr>
<tr><td><code>COPY … FROM STDIN;</code> followed by data and <code>\\.</code></td><td>The data is streamed to the server</td></tr>
<tr><td><code>\\set name value</code>, <code>\\unset</code>, <code>:name</code>, <code>:'name'</code>, <code>:"name"</code>, <code>:{{?name}}</code></td><td>psql variables, interpolated before each statement runs. trek's variables are psql variables too, so <code>:'schema'</code> and <code>{{schema}}</code> both work.</td></tr>
<tr><td><code>\\if</code>, <code>\\elif</code>, <code>\\else</code>, <code>\\endif</code></td><td>Conditional sections, on true/false, on/off, yes/no or 1/0, usually with a variable: <code>\\if :is_prod</code></td></tr>
<tr><td><code>\\echo</code>, <code>\\qecho</code>, <code>\\warn</code></td><td>Shown as server messages (with <code>-v</code>)</td></tr>
<tr><td><code>\\gexec</code></td><td>Runs every value the query returns as a statement</td></tr>
<tr><td><code>\\g</code>, <code>\\gx</code> without an argument</td><td>Ends the statement, like <code>;</code></td></tr>
<tr><td><code>\\set ON_ERROR_STOP</code>, <code>\\pset</code>, <code>\\timing</code>, <code>\\x</code>, <code>\\d…</code> and other display commands</td><td>Ignored: they only change how psql shows results</td></tr>
</table>
<p>Commands that would act outside the script are errors that the linter reports before anything runs: <code>\\connect</code>, <code>\\gset</code>, <code>\\copy … to</code>, <code>\\copy … from program</code>, <code>\\o</code>, <code>\\!</code>, <code>\\prompt</code>, <code>\\e</code> and backquoted shell commands.</p>
{sql('''\\set ON_ERROR_STOP on
\\ir ../shared/lookup-tables.sql

\\if :is_prod
  \\echo skipping demo data in production
\\else
  \\copy public.country (code, name) from 'data/countries.csv' with (format csv, header)
\\endif

SELECT format('GRANT SELECT ON %I.%I TO reporting', schemaname, tablename)
FROM pg_tables WHERE schemaname = :'schema' \\gexec''', "changes/reference-data/deploy.sql")}

<h2 id="linter">Linter</h2>
<table>
<tr><th>Code</th><th>Severity</th><th>Finding</th></tr>
<tr><td><code>TREK001</code></td><td>Error</td><td><code>CREATE/DROP INDEX CONCURRENTLY</code>, <code>REINDEX … CONCURRENTLY</code>, <code>VACUUM</code>, <code>CREATE/DROP DATABASE</code>, <code>ALTER SYSTEM</code>, tablespace and subscription commands in a change that is not <code>!notx</code></td></tr>
<tr><td><code>TREK003</code></td><td>Error</td><td><code>BEGIN</code>, <code>COMMIT</code>, <code>ROLLBACK</code> or <code>END</code> in a transactional change: it would end trek's transaction. (Inside function bodies and <code>DO</code> blocks they are fine.)</td></tr>
<tr><td><code>TREK005</code></td><td>Error</td><td>psql commands trek cannot run (<code>\\connect</code>, <code>\\gset</code>, <code>\\copy … to</code>, shell and interactive commands, see <a href="#psql">psql scripts</a>), and unbalanced <code>\\if</code>/<code>\\endif</code></td></tr>
<tr><td><code>TREK007</code></td><td>Warning</td><td><code>ALTER TYPE … ADD VALUE</code> in a transaction: the new value cannot be used until it commits</td></tr>
</table>

<h2>Schema fingerprint</h2>
<p>The fingerprint covers:</p>
<ul>
  <li>schemas and extensions (with their versions);</li>
  <li>tables (partitioning, inheritance, row-level security, replica identity, storage parameters, tablespace), foreign tables, columns (types, defaults, identity, generated, collations, storage settings);</li>
  <li>constraints, indexes, statistics objects, rules, triggers, event triggers and row-level security policies;</li>
  <li>views and materialized views, functions, procedures, aggregates, operators and casts;</li>
  <li>sequences; enum, domain, composite and range types; collations; text search configurations and dictionaries;</li>
  <li>publications and subscriptions; foreign data wrappers, servers and user mappings;</li>
  <li>comments, and privileges: GRANTs on tables, columns, sequences, functions, schemas and types, and default privileges.</li>
</ul>
<p>Definitions come from PostgreSQL's own <code>pg_get_*def</code> functions with an empty <code>search_path</code> (set inside a read-only transaction, so your session is untouched), so names are always schema-qualified and identical databases fingerprint identically. Left out on purpose: objects that belong to extensions, identity sequences, the trek journal schema, object owners (they usually differ between environments) and sequence values (they are data).</p>
<p>Two parts can be left out per environment:</p>
{yaml('''environments:
  prod:
    schemaFingerprint:
      partitionBoundaries: ignore   # partitions a job creates and drops (pg_partman, cron) are not drift
      privileges: ignore            # GRANTs managed outside trek are not drift''', "trek.yaml")}
<p>With <code>partitionBoundaries: ignore</code>, partitions and everything on them are left out; the partitioned table and its partition key still count.</p>

<h2>Journal and lock</h2>
<p>The journal tables are the same as on SQL Server, in schema <code>trek</code> (<code>stateSchema</code>). The deploy lock is a session-level advisory lock (<code>pg_try_advisory_lock</code>), as Flyway and Sqitch use too, so deploys must hold one server connection for the whole run: connect directly, or through PgBouncer in session pooling mode, not transaction pooling.</p>

<h2>Not available</h2>
<ul>
  <li>psql commands that act outside the script, such as <code>\\connect</code> and <code>\\gset</code> (see <a href="#psql">psql scripts</a>).</li>
  <li>Deploying through a transaction-pooling connection pooler (see above).</li>
  <li>Always Encrypted, <code>entraIntegrated</code> and <code>entraPassword</code> are SQL Server features.</li>
</ul>
""")



def converting():
    return doc("docs/converting/", "Converting between databases", "Move a live database between SQL Server, PostgreSQL, MySQL, MariaDB, Oracle and SQLite, in any direction: its schema becomes a new trek project for the provider you choose, then its rows are copied and checked.", f"""
{sh('''trek convert schema -C db -e prod --to postgresql --out ../db-pg   # read prod's catalog, write a PostgreSQL project
# read ../db-pg/CONVERSION.md, set the connection in ../db-pg/trek.yaml
trek plan check -C ../db-pg
trek deploy -C ../db-pg                                       # create the schema in PostgreSQL
trek convert data -C db -e prod --target ../db-pg             # copy every row, compare counts
trek verify -C ../db-pg''')}
<p>The source is an environment of the project in <code>-C</code>, or any database: <code>--from-provider sqlserver --connection-string "..."</code>. <code>--to</code> names the target provider and is always required: any supported database converts to any other (for example <code>trek convert schema --from-provider sqlite --connection-string "Data Source=app.db" --to postgresql --out db</code>). Conversion reads the database itself (its catalog), not the project's scripts, so it also works for databases trek has never managed.</p>

<h2 id="what">What is converted</h2>
<table>
<tr><th>Object</th><th>How</th></tr>
<tr><td>Schemas, sequences, tables, columns, defaults, computed columns, primary keys, unique and check constraints</td><td>Changes <code>convert-schemas</code>, <code>convert-types</code>, <code>convert-sequences</code>, <code>convert-tables</code>, each with a revert. Types are mapped (table below); defaults and checks are translated.</td></tr>
<tr><td>Foreign keys, indexes (including filtered and included columns)</td><td>Changes <code>convert-foreign-keys</code> and <code>convert-indexes</code>, after the tables. On PostgreSQL, foreign keys are <code>DEFERRABLE</code> so data can be loaded in any order.</td></tr>
<tr><td>Enums and domains (PostgreSQL), alias types (SQL Server)</td><td>An enum becomes <code>nvarchar</code> with a <code>CHECK (... IN (...))</code>; domains and alias types map to each other, and a domain's checks are added to each column that uses it.</td></tr>
<tr><td>Views, functions, procedures, triggers</td><td>Translated statement by statement into repeatables (<code>repeatable/views</code>, <code>functions</code>, <code>procedures</code>, <code>triggers</code>) with <code>-- trek:requires</code> lines so they are created in dependency order. Functions that defaults or checks call are created by a change before the tables.</td></tr>
<tr><td>Comments (<code>COMMENT ON</code>, <code>MS_Description</code>)</td><td>Carried over.</td></tr>
</table>
<p>Partitioning, system versioning, Always Encrypted, masks, table types, synonyms, exclusion constraints, aggregates, and routines in languages other than SQL and PL/pgSQL are listed under "Not converted" in <code>CONVERSION.md</code>.</p>

<h2 id="review">CONVERSION.md and REVIEW markers</h2>
<p>Tables, keys and indexes convert mechanically. Code is translated as far as it can be done faithfully; everything that needs a person (a construct with no counterpart, a behaviour that differs, a guess) is marked <code>/* REVIEW trek convert: ... */</code> in the script, listed at the top of the file, and collected in <code>CONVERSION.md</code> with the type mappings and every renamed identifier. Nothing is dropped silently: an object that cannot be translated at all is written with its original text commented out.</p>

<h2 id="names">Names</h2>
<p>Converting to PostgreSQL lowercases identifiers by default, so existing unquoted queries keep working (PostgreSQL lowercases them too): <code>dbo.CustomerOrder.FirstName</code> becomes <code>public.customerorder.firstname</code>. <code>--names snake</code> gives <code>public.customer_order.first_name</code>; <code>--names keep</code> keeps the exact case (then every reference must be double-quoted). Converting to SQL Server keeps names as they are. <code>dbo</code> and <code>public</code> map to each other. Two names that would collide after mapping stop the conversion.</p>

<h2 id="behaviour">Behaviour differences handled</h2>
<table>
<tr><th>Difference</th><th>What the conversion does</th></tr>
<tr><td>SQL Server compares text case-insensitively (<code>_CI_</code> collations)</td><td>PostgreSQL text columns get the nondeterministic collation <code>trek_ci</code>, so equality, ordering and unique keys stay case-insensitive; translated <code>LIKE</code> uses <code>ILIKE</code>. <code>--case-sensitive</code> turns this off.</td></tr>
<tr><td>T-SQL has no boolean values</td><td><code>bit</code> and <code>boolean</code> map to each other; <code>flag = 1</code> becomes <code>flag = true</code>, and a PostgreSQL condition used as a value becomes <code>CASE WHEN ... THEN 1 ELSE 0 END</code>.</td></tr>
<tr><td>Unique constraints and NULL</td><td>SQL Server allows one NULL in a unique column, PostgreSQL many. To SQL Server, a unique constraint on nullable columns becomes a filtered unique index; to PostgreSQL it is flagged (add <code>NULLS NOT DISTINCT</code> to keep SQL Server's rule).</td></tr>
<tr><td>SQL Server triggers work on whole statements (<code>inserted</code>, <code>deleted</code>)</td><td>To PostgreSQL: statement-level triggers with transition tables named <code>inserted</code> and <code>deleted</code>. To SQL Server: statement triggers map directly; row triggers loop over <code>inserted</code>/<code>deleted</code>, and a BEFORE trigger's changes to <code>NEW</code> are written back by primary key.</td></tr>
<tr><td>PostgreSQL functions may change data; SQL Server functions may not</td><td>Such functions become procedures (callers use <code>EXEC</code>; a scalar result becomes an <code>OUTPUT</code> parameter <code>@result</code>).</td></tr>
<tr><td><code>SCOPE_IDENTITY()</code>, <code>RETURNING</code>, <code>OUTPUT</code></td><td><code>INSERT ...; SET @id = SCOPE_IDENTITY()</code> becomes <code>INSERT ... RETURNING id INTO v_id</code>; <code>RETURNING</code> becomes <code>OUTPUT ... INTO</code> a table variable.</td></tr>
<tr><td>Dates and intervals</td><td><code>DATEADD</code>/<code>DATEDIFF</code>/<code>DATEPART</code> and PostgreSQL interval arithmetic, <code>date_trunc</code>, <code>extract</code> and common <code>to_char</code>/<code>CONVERT</code> formats are translated.</td></tr>
</table>

<h2 id="types">Type mapping</h2>
<table>
<tr><th>SQL Server</th><th>PostgreSQL</th></tr>
<tr><td><code>int</code>, <code>bigint</code>, <code>smallint</code>, <code>tinyint</code></td><td><code>integer</code>, <code>bigint</code>, <code>smallint</code>, <code>smallint</code> with a 0–255 check</td></tr>
<tr><td><code>bit</code></td><td><code>boolean</code></td></tr>
<tr><td><code>decimal(p,s)</code>, <code>money</code></td><td><code>numeric(p,s)</code>, <code>numeric(19,4)</code> (<code>numeric</code> without precision becomes <code>decimal(38,10)</code>)</td></tr>
<tr><td><code>nvarchar(n)</code>, <code>nvarchar(max)</code>, <code>nchar(n)</code></td><td><code>varchar(n)</code>, <code>text</code>, <code>char(n)</code></td></tr>
<tr><td><code>datetime2(p)</code>, <code>datetime</code>, <code>datetimeoffset(p)</code></td><td><code>timestamp(p)</code>, <code>timestamp(3)</code>, <code>timestamptz(p)</code> (at most 6 fractional digits; the original offset is not kept)</td></tr>
<tr><td><code>uniqueidentifier</code>, <code>varbinary</code>, <code>xml</code></td><td><code>uuid</code>, <code>bytea</code>, <code>xml</code></td></tr>
<tr><td><code>nvarchar(max)</code> with <code>ISJSON</code></td><td><code>json</code>, <code>jsonb</code>, and arrays (stored as JSON arrays)</td></tr>
<tr><td><code>IDENTITY(s,i)</code></td><td><code>GENERATED BY DEFAULT AS IDENTITY</code></td></tr>
</table>

<h2 id="sqlite">SQLite</h2>
<p>SQLite is a different shape of database, so converting to or from it changes more than the dialect:</p>
<table>
<tr><th>Topic</th><th>What the conversion does</th></tr>
<tr><td>Schemas</td><td>SQLite has none. Tables in the source's default schema keep their names; others get the schema as a prefix (<code>sales.Customer</code> becomes <code>sales_customer</code>). From SQLite, everything lands in <code>dbo</code> or <code>public</code>.</td></tr>
<tr><td>Types</td><td>To SQLite, columns keep a descriptive declared type (<code>VARCHAR(50)</code>, <code>DATETIME</code>, <code>BOOLEAN</code>, <code>NUMERIC(12,2)</code>) whose affinity stores the values; dates are ISO 8601 text (UTC for time-zone-aware values), booleans 0/1 with a check, JSON with <code>json_valid</code>. Decimals with fractions become REAL in SQLite: keep money in integer cents if exactness matters. From SQLite, declared types are read with SQLite's affinity rules; a column with no declared type becomes text.</td></tr>
<tr><td>Keys</td><td><code>INTEGER PRIMARY KEY</code> (the rowid) and identities map to each other (<code>AUTOINCREMENT</code>, so numbers are never reused). Foreign keys are part of <code>CREATE TABLE</code> in SQLite. <code>COLLATE NOCASE</code> maps to the case-insensitive collations on the other side.</td></tr>
<tr><td>Sequences, functions, procedures</td><td>SQLite has none. Sequences and the defaults that use them are dropped and flagged; routines are kept commented out. A function whose body is a single expression is written in place where views use it.</td></tr>
<tr><td>Triggers</td><td>SQLite triggers are row-level, one event each, and hold only SQL. To SQLite: PL/pgSQL and T-SQL logic is flattened (IF branches become WHERE guards, RAISE becomes <code>RAISE(ABORT, ...)</code>, a BEFORE trigger's changes to NEW become an UPDATE of the row, statement triggers run per row over that row). From SQLite: each trigger becomes a PL/pgSQL trigger function, or a SQL Server trigger over <code>inserted</code>/<code>deleted</code>.</td></tr>
<tr><td>Views</td><td>SQLite functions (<code>ifnull</code>, <code>instr</code>, <code>group_concat</code>, <code>strftime</code>, <code>datetime('now', '-30 days')</code>, <code>iif</code> ...) and PostgreSQL and T-SQL ones are mapped to each other. SQL Server and SQLite convert by way of PostgreSQL's syntax, so both directions use the same, tested mappings.</td></tr>
<tr><td>SQLite versions</td><td>The converted project runs on SQLite 3.26 and later, the default <code>sqlite.minVersion</code> ({link("docs/sqlite/#versions", "SQLite versions")}), so syntax SQLite learned later is written the older way: <code>-&gt;</code> and <code>-&gt;&gt;</code> become <code>json_extract</code>, <code>NULLS LAST</code> an <code>IS NULL</code> sort key, an aggregate's <code>FILTER (WHERE ...)</code> a <code>CASE</code> inside it, <code>RIGHT JOIN</code> a <code>LEFT JOIN</code>, and <code>UPDATE ... FROM</code> in a trigger correlated subqueries. What has no older form (generated columns, <code>FULL JOIN</code>, <code>ORDER BY</code> inside an aggregate) is kept or left out with a REVIEW marker naming the SQLite version it needs.</td></tr>
</table>

<h2 id="mysql">MySQL</h2>
<p>MySQL 8.4 and 9.7 convert to and from every other provider. MySQL and SQL Server or SQLite convert by way of PostgreSQL's syntax, like SQLite does, so every direction uses the same, tested mappings.</p>
<table>
<tr><th>Topic</th><th>What the conversion does</th></tr>
<tr><td>Schemas</td><td>A MySQL schema is a database, and the converted project works inside the environment's database. As with SQLite, tables in the source's default schema keep their names and others get the schema as a prefix (<code>sales.Customer</code> becomes <code>sales_Customer</code>). From MySQL, everything lands in <code>dbo</code> or <code>public</code>.</td></tr>
<tr><td>Types</td><td>To MySQL: <code>boolean</code> and <code>bit</code> become <code>TINYINT(1)</code>, text without a length <code>LONGTEXT</code> (<code>VARCHAR(255)</code> in keys and indexes, which cannot hold <code>LONGTEXT</code>), <code>uuid</code> <code>CHAR(36)</code>, PostgreSQL enums <code>ENUM(...)</code>, arrays and <code>jsonb</code> <code>JSON</code>, time-zone-aware timestamps <code>DATETIME</code> in UTC. From MySQL: <code>TINYINT(1)</code> becomes a boolean, unsigned integers the next larger signed type, <code>ENUM</code> and <code>SET</code> text with a check of the allowed values, <code>YEAR</code> <code>smallint</code>, <code>JSON</code> <code>jsonb</code> or checked JSON text.</td></tr>
<tr><td>Keys and identities</td><td>Identities and <code>AUTO_INCREMENT</code> map to each other, continuing after the copied rows. MySQL has no sequences: they are left out and flagged. Every table is InnoDB with <code>utf8mb4</code>; a case-insensitive source gets <code>utf8mb4_0900_as_ci</code>, a case-sensitive one <code>utf8mb4_0900_as_cs</code>. MySQL has no filtered indexes or <code>INCLUDE</code> columns: a filter is dropped (a filtered unique index is left out) and flagged. An expression index over text is cast to <code>CHAR(255)</code>, since MySQL cannot index <code>TEXT</code>.</td></tr>
<tr><td>Views</td><td>MySQL functions and operators (<code>IFNULL</code>, <code>IF</code>, <code>CONCAT</code>, <code>GROUP_CONCAT</code>, <code>DATE_FORMAT</code>, <code>DATE_ADD</code> and <code>INTERVAL</code>, <code>TIMESTAMPDIFF</code>, <code>JSON_EXTRACT</code> and <code>-&gt;&gt;</code>, <code>&lt;=&gt;</code>, <code>LIMIT a, b</code> ...) and their PostgreSQL, T-SQL and SQLite counterparts are mapped to each other. <code>LIKE</code> and <code>REGEXP</code> ignore case in MySQL's usual collations, so they become <code>ILIKE</code> and <code>~*</code>; <code>GROUP_CONCAT</code>'s 1024-byte limit is flagged.</td></tr>
<tr><td>Functions, procedures, triggers</td><td>Not translated yet, in either direction: they are written commented out with a REVIEW marker, and a view that calls one of them is commented out too, until it is rewritten.</td></tr>
</table>

<h2 id="mariadb">MariaDB</h2>
<p>MariaDB 10.11, 11.4, 11.8 and 12.3 convert to and from every other provider, MySQL included. Everything in the MySQL section above applies, with these differences:</p>
<table>
<tr><th>Topic</th><th>What the conversion does</th></tr>
<tr><td>Types</td><td>To MariaDB: <code>uuid</code> and <code>uniqueidentifier</code> become <code>UUID</code>, PostgreSQL <code>inet</code> <code>INET6</code>, JSON stays <code>JSON</code> (which MariaDB stores as checked <code>LONGTEXT</code>). From MariaDB: <code>UUID</code> becomes <code>uuid</code> or <code>uniqueidentifier</code>, <code>INET4</code>/<code>INET6</code> <code>inet</code> or text, and a JSON column is recognized by its <code>json_valid</code> check.</td></tr>
<tr><td>Sequences</td><td>MariaDB has them: sequences convert both ways, and <code>nextval</code>/<code>NEXT VALUE FOR</code> defaults become <code>NEXTVAL(seq)</code>. To MySQL, which has none, they are flagged.</td></tr>
<tr><td>Collations</td><td>Tables use <code>utf8mb4_uca1400_as_ci</code> or <code>utf8mb4_uca1400_as_cs</code>, MariaDB's own Unicode collations.</td></tr>
<tr><td>Indexes</td><td>MariaDB has no expression indexes: each expression becomes a <code>VIRTUAL</code> generated column, indexed, and flagged (check the column's guessed type).</td></tr>
<tr><td>Views</td><td>MariaDB has no <code>-&gt;</code>/<code>-&gt;&gt;</code> operators or <code>REGEXP_LIKE</code>: JSON paths use <code>JSON_EXTRACT</code>/<code>JSON_VALUE</code>, and <code>~</code>/<code>~*</code> become <code>REGEXP</code> with an inline <code>(?-i)</code>/<code>(?i)</code> flag, so case sensitivity does not depend on the collation.</td></tr>
<tr><td>MySQL and MariaDB</td><td>Converting between them keeps column types as they are (<code>ENUM</code>, <code>SET</code>, unsigned integers) and translates views and defaults by way of PostgreSQL's syntax, like every other pair.</td></tr>
</table>

<h2 id="oracle">Oracle</h2>
<p>Oracle Database 19c and 26ai convert to and from every other provider. The converted project runs on 19c (<code>oracle.minVersion: 19</code>). Oracle and every provider but PostgreSQL convert by way of PostgreSQL's syntax, so each direction uses the same, tested mappings.</p>
<table>
<tr><th>Topic</th><th>What the conversion does</th></tr>
<tr><td>Schemas and names</td><td>A schema is a user, and the converted project works in the environment's schema: tables in the source's default schema keep their names, others get the schema as a prefix (<code>sales.Customer</code> becomes <code>SALES_CUSTOMER</code>). Names are upper-cased, as Oracle stores unquoted names, so existing unquoted queries keep working (<code>--names upper</code>, the default; <code>--names snake</code> gives <code>CUSTOMER_ORDER</code>; <code>--names keep</code> keeps the exact case, quoted). From Oracle, names are lower-cased for PostgreSQL and kept for the others.</td></tr>
<tr><td>Types</td><td>To Oracle: integers become <code>NUMBER(5)</code>, <code>NUMBER(10)</code> or <code>NUMBER(19)</code>, decimals <code>NUMBER(p,s)</code>, booleans <code>NUMBER(1)</code> with a check, <code>varchar(n)</code> <code>VARCHAR2(n CHAR)</code>, PostgreSQL's and SQLite's unbounded <code>text</code> <code>VARCHAR2(4000 CHAR)</code> (so it can be compared and sorted; a longer value fails to load), explicitly large text (<code>nvarchar(max)</code>, <code>longtext</code>) <code>CLOB</code>, binary <code>RAW(n)</code> or <code>BLOB</code>, <code>uuid</code> <code>VARCHAR2(36 CHAR)</code>, JSON a <code>CLOB</code> with an <code>IS JSON</code> check, <code>time</code> an <code>INTERVAL DAY TO SECOND</code>, time-zone-aware timestamps <code>TIMESTAMP WITH TIME ZONE</code>. From Oracle: <code>NUMBER(p)</code> becomes the smallest integer that holds it (<code>NUMBER(19)</code> is <code>bigint</code>), <code>DATE</code> becomes <code>timestamp(0)</code>, since it holds a time of day too, <code>CLOB</code> text, <code>BLOB</code> and <code>RAW</code> binary.</td></tr>
<tr><td>Keys and identities</td><td>Identities become <code>GENERATED BY DEFAULT AS IDENTITY</code> and sequences Oracle sequences; both continue after the copied rows. Foreign keys are <code>DEFERRABLE</code>, so data loads in any order; Oracle has no <code>ON UPDATE</code> actions, filtered indexes or <code>INCLUDE</code> columns, so those are flagged (a filtered unique index is left out). Computed columns become virtual columns. Oracle compares text case-sensitively: a case-insensitive source is flagged.</td></tr>
<tr><td>Views and expressions</td><td>PostgreSQL to Oracle: <code>FROM DUAL</code>, <code>OFFSET</code>/<code>FETCH</code>, <code>MINUS</code>, <code>LISTAGG</code>, <code>REGEXP_LIKE</code>, <code>TRUNC</code> for <code>date_trunc</code>, <code>ADD_MONTHS</code> and <code>INTERVAL</code> arithmetic, <code>JSON_VALUE</code>, and booleans as 1 and 0. Oracle to PostgreSQL: <code>NVL</code>, <code>NVL2</code>, <code>DECODE</code>, <code>SYSDATE</code>, <code>ROWNUM &lt;= n</code>, <code>(+)</code> outer joins, <code>TRUNC</code> and <code>ADD_MONTHS</code>, <code>LISTAGG</code>, <code>seq.NEXTVAL</code>. Oracle stores <code>''</code> as NULL and its <code>||</code> skips NULLs; where that changes a result it is flagged.</td></tr>
<tr><td>Functions, procedures, triggers</td><td>Translated statement by statement, PL/pgSQL to PL/SQL and back, and from SQL Server's T-SQL and to it by way of PL/pgSQL: declarations (<code>%TYPE</code>, <code>%ROWTYPE</code>, cursors), <code>IF</code>, <code>CASE</code>, loops (<code>FOR r IN (query)</code>, cursor loops, <code>REVERSE</code>), <code>EXIT WHEN</code>, exception handlers (<code>NO_DATA_FOUND</code> is <code>no_data_found</code>, <code>DUP_VAL_ON_INDEX</code> <code>unique_violation</code>), <code>COMMIT</code>. Oracle's <code>SELECT INTO</code> raises <code>NO_DATA_FOUND</code> where PL/pgSQL leaves NULL, so it becomes <code>SELECT INTO STRICT</code>, and the other way round it is wrapped in a handler. <code>RAISE_APPLICATION_ERROR(-20001, msg)</code> becomes <code>RAISE EXCEPTION</code> with SQLSTATE <code>TK001</code> (and back), so callers can still tell the errors apart; <code>SQL%ROWCOUNT</code> and <code>FOUND</code>, <code>DBMS_OUTPUT.PUT_LINE</code> and <code>RAISE NOTICE</code>, and <code>CALL p()</code> and <code>p();</code> map to each other. A trigger becomes a trigger function and <code>CREATE TRIGGER</code> (<code>:NEW</code> as <code>NEW</code>, <code>INSERTING</code> as <code>TG_OP = 'INSERT'</code>), or the other way, one Oracle trigger; a statement trigger over transition tables (and every SQL Server trigger) becomes a row trigger that reads <code>:NEW</code> and <code>:OLD</code> as a one-row table. PL/SQL takes no subquery inside an expression, so one in a condition or assignment is worked out with <code>SELECT ... INTO</code> first. Not translated, written commented out with a REVIEW marker: packages (specification and body as one entry), pipelined and set-returning functions (<code>RETURNS TABLE</code>), compound triggers, <code>BULK COLLECT</code> and <code>FORALL</code>, and routines in other languages.</td></tr>
<tr><td>Data</td><td>Rows load in one transaction with foreign keys deferred and the target's triggers disabled until the commit. Empty strings in a <code>NOT NULL</code> column stop the load with an explanation, since Oracle stores them as NULL.</td></tr>
</table>

<h2 id="data">Copying the data</h2>
<p><code>trek convert data</code> copies every table, parents before children, with the same name mapping <code>convert schema</code> used (it reads <code>convert.json</code> in the converted project). Into SQL Server it uses bulk copy (identity values kept, triggers not fired, constraints checked afterwards); into PostgreSQL, <code>COPY</code> in one transaction with foreign keys deferred and user triggers off; into SQLite, prepared inserts in one transaction with foreign keys deferred and the tables' triggers set aside until the commit; into MySQL and MariaDB, multi-row inserts in one transaction with foreign key checks off, and every foreign key checked by query before the commit (neither can turn triggers off, so the target's triggers fire for each row). PostgreSQL, SQLite, MySQL and MariaDB loads leave nothing behind when they fail. Identities and sequences are moved past the copied values, and row counts are compared at the end (exit code 1 when they differ).</p>
<p>The target tables must be empty; <code>--truncate</code> empties them first. <code>--tables "sales.*"</code> copies only some. Run it after deploying the converted project, while the source is not being written to.</p>
<p>A SQLite target with a relative <code>database:</code> could be two files: one relative to the folder you run <code>convert data</code> in, one relative to the converted project (where it is if you deployed from that folder). trek uses the one that exists, and stops if both or neither do rather than load or create the wrong file.</p>
""")

def upgrading():
    return doc("docs/upgrading/", "Upgrading from Badger SQL Migrate", "Badger SQL Migrate (bsm, NuGet Badger.SqlMigrate, 0.3.0 and earlier) is now Badger Trek. Rename the project files, move each database's journal once, and keep the full history.", f"""
<p>Badger Trek 0.4.0 is the same tool under a new name, and a clean break: it reads nothing Badger SQL Migrate wrote. The journal layout did not change, only its name, so nothing has to be redeployed. trek stops with this page's steps when it finds a <code>bsm.yaml</code> without a <code>trek.yaml</code>, or a database with a Badger SQL Migrate journal and no Badger Trek journal, instead of treating the database as empty.</p>

<h2 id="tool">1. Install Badger Trek</h2>
{sh('''dotnet tool uninstall --global Badger.SqlMigrate
dotnet tool install --global Badger.Trek''')}
<p>With a local tool manifest, use <code>dotnet tool uninstall Badger.SqlMigrate</code> and <code>dotnet tool install Badger.Trek</code>; the command is <code>dotnet trek</code>. In pipelines, replace <code>bsm</code> with <code>trek</code> and rebuild {link("docs/bundles/", "bundles")} with <code>trek bundle create</code>.</p>

<h2 id="project">2. Rename the project</h2>
{sh('''git mv bsm.yaml trek.yaml
git mv bsm.plan trek.plan''')}
<table>
<tr><th>Badger SQL Migrate</th><th>Badger Trek</th></tr>
<tr><td><code>bsm.yaml</code>, <code>bsm.plan</code></td><td><code>trek.yaml</code>, <code>trek.plan</code></td></tr>
<tr><td><code>-- bsm:preprocess off</code>, <code>-- bsm:requires</code></td><td><code>-- trek:preprocess off</code>, <code>-- trek:requires</code></td></tr>
<tr><td><code>{{bsm.provider}}</code>, <code>{{bsm.version}}</code>, <code>{{bsm.schema}}</code></td><td><code>{{trek.provider}}</code>, <code>{{trek.version}}</code>, <code>{{trek.schema}}</code></td></tr>
<tr><td><code>BSM_*</code> environment variables, <code>~/.bsm</code></td><td><code>TREK_*</code>, <code>~/.trek</code> (saved Entra sign-ins are not carried over: sign in again)</td></tr>
<tr><td>Lint codes <code>BSM001</code>…</td><td><code>TREK001</code>…</td></tr>
</table>
<p>Run <code>trek plan check</code>: the plan head is the same as before if only the files were renamed.</p>

<h2 id="journal">3. Move each database's journal</h2>
<p>Badger SQL Migrate kept its journal in state schema <code>bsm</code> (tables <code>bsm_*</code> on SQLite); Badger Trek uses <code>trek</code>. Move it once per database, with the same rights a deploy has. trek prints the exact SQL for the database when it stops, and it never runs it itself:</p>
<h3>SQL Server and Azure SQL</h3>
{sql('''IF SCHEMA_ID(N'trek') IS NULL EXEC(N'CREATE SCHEMA [trek]');
ALTER SCHEMA [trek] TRANSFER [bsm].[meta];
ALTER SCHEMA [trek] TRANSFER [bsm].[changes];
ALTER SCHEMA [trek] TRANSFER [bsm].[repeatables];
ALTER SCHEMA [trek] TRANSFER [bsm].[events];
ALTER SCHEMA [trek] TRANSFER [bsm].[schema_snapshots];
DROP SCHEMA [bsm];''')}
<h3>PostgreSQL</h3>
{sql('''CREATE SCHEMA IF NOT EXISTS "trek";
ALTER TABLE "bsm".meta SET SCHEMA "trek";
ALTER TABLE "bsm".changes SET SCHEMA "trek";
ALTER TABLE "bsm".repeatables SET SCHEMA "trek";
ALTER TABLE "bsm".events SET SCHEMA "trek";
ALTER TABLE "bsm".schema_snapshots SET SCHEMA "trek";
DROP SCHEMA "bsm";''')}
<h3>SQLite</h3>
{sql('''ALTER TABLE bsm_meta RENAME TO trek_meta;
ALTER TABLE bsm_changes RENAME TO trek_changes;
ALTER TABLE bsm_repeatables RENAME TO trek_repeatables;
ALTER TABLE bsm_events RENAME TO trek_events;
ALTER TABLE bsm_schema_snapshots RENAME TO trek_schema_snapshots;''')}
<p>The final <code>DROP SCHEMA</code> fails if anything else is left in <code>bsm</code>, which is the point: nothing of yours is dropped. To leave the journal where it is instead, set <code>stateSchema: bsm</code> on each environment in <code>trek.yaml</code> (see {link("docs/journal/", "Journal tables")}); trek then uses it as its own.</p>

<h2 id="check">4. Check</h2>
{sh('''trek status -e prod     # up to date and certified, same head as before
trek verify -e prod     # same schema fingerprint
trek log -e prod        # the history from Badger SQL Migrate''')}
<p>Renaming <code>-- bsm:</code> directives or <code>{{bsm.*}}</code> variables inside changes that are already deployed changes their hashes, and trek reports them as edited after deployment. Those edits are harmless: accept them once with <code>trek repair</code> (see {link("docs/fixing-changes/", "Fixing deployed changes")}). A repeatable whose text changed is simply applied again on the next deploy.</p>
""")


def journal():
    return doc("docs/journal/", "Journal tables", "What trek stores in each database, and where.", f"""
<p>Where the journal lives depends on the database; <code>stateSchema</code> (default <code>trek</code>) names the schema or the table prefix:</p>
<table>
<tr><th>Database</th><th>Tables</th></tr>
<tr><td>SQL Server, PostgreSQL</td><td>Schema <code>trek</code>: <code>trek.changes</code>, <code>trek.events</code> ...</td></tr>
<tr><td>MySQL, MariaDB</td><td>The environment's database: <code>trek_changes</code>, <code>trek_events</code> ...</td></tr>
<tr><td>Oracle</td><td>The deploy schema: <code>TREK_CHANGES</code>, <code>TREK_EVENTS</code> ...</td></tr>
<tr><td>SQLite</td><td>The database file: <code>trek_changes</code>, <code>trek_events</code> ...</td></tr>
</table>
<table>
<tr><th>Table</th><th>Contents</th></tr>
<tr><td><code>trek.changes</code></td><td>One row per applied change: sequence, name, script hash, chain id, deploy/revert/verify scripts, flags, deployed at/by/host, tool version, duration, out-of-order and baseline flags, rendered hashes</td></tr>
<tr><td><code>trek.repeatables</code></td><td>Current and previous script and hash of each repeatable, applied at/by</td></tr>
<tr><td><code>trek.events</code></td><td>Append-only log: deploy, revert, fail (with the error), repeatable, baseline, resource, repair; actor, host, tool version, environment</td></tr>
<tr><td><code>trek.schema_snapshots</code></td><td>Schema fingerprint and canonical dump after each run, with the head chain id</td></tr>
<tr><td><code>trek.meta</code></td><td><code>state_version</code> (journal layout) and <code>environment</code> (owner)</td></tr>
</table>
{sql('''-- what is deployed, in order
SELECT sequence, name, deployed_at, deployed_by, applied_out_of_order FROM trek.changes ORDER BY sequence;

-- recent failures (SQL Server: SELECT TOP (20) ... instead of LIMIT)
SELECT at, name, message, actor, host FROM trek.events WHERE kind = 'fail' ORDER BY id DESC LIMIT 20;''')}
<p>Badger Trek creates the schema and tables on the first deploy and upgrades them itself; a newer journal than the tool understands stops the tool with a message to upgrade. Change the schema name with <code>stateSchema</code>. Do not edit these tables by hand: they are the certificate.</p>
""")


def troubleshooting():
    items = [
        ("“These changes were edited after they were deployed”", "A deployed change's scripts changed (even whitespace). For new behaviour, restore the deployed version and use <code>trek rework</code>; for a harmless edit such as a revert fix, use <code>trek repair</code>. See " + link("docs/fixing-changes/", "Fixing deployed changes") + "."),
        ("“This database belongs to environment 'test'…”", "You are pointing one environment's settings at another environment's database. Check <code>--env</code> and the host/database. If the database was copied on purpose, pass <code>--claim-environment</code> once."),
        ("“Timed out … waiting for the deploy lock”", "Another deploy is running against the database. Wait, or raise <code>lockTimeoutSeconds</code>."),
        ("“This database has a Badger SQL Migrate journal …” or “… but bsm.yaml is there”", "The project or database comes from Badger SQL Migrate, trek's earlier name. Rename the project files and move the journal once, as the message shows; see " + link("docs/upgrading/", "Upgrading from Badger SQL Migrate") + "."),
        ("“… cannot run inside a transaction”", "Lint TREK001. Mark the change <code>!notx</code> in the plan and make the script re-runnable."),
        ("“unknown variable {x}”", "Define it under <code>variables:</code>, pass <code>--var x=…</code>, write <code>{{x}}</code> for a literal, or set <code>preprocessor.unknown: keep</code>."),
        ("“renders differently than when it was deployed”", "A variable used by the change changed value. Run <code>trek vars</code>; restore the value, or use <code>--allow-variable-drift</code> if the change is intended."),
        ("“Changes … come before changes already deployed” (strict ordering)", "A change merged above changes already in this database. In dev, use <code>--ordering dependency</code> or <code>rebase</code>; production should never see this if it only receives released plans."),
        ("“schema drift”", "Something changed the schema outside trek. <code>trek diff-schema</code> lists what changed since the last deploy; then either undo it or capture it as a new change. See " + link("docs/drift/", "Schema drift") + "."),
        ("TREK004 (SQL Server): “SYSTEM_VERSIONING is turned OFF … and not turned back ON”", "The script switches versioning off (usually to change the table) but never back on. Add <code>ALTER TABLE … SET (SYSTEM_VERSIONING = ON (HISTORY_TABLE = …))</code> at the end, or drop the table if that is the intent. See " + link("docs/temporal-partitions/", "Temporal tables and partitions") + "."),
        ("“Bundle … failed verification”", "A file in the bundle was changed, added or removed after it was built. Rebuild it from source control with <code>trek bundle create</code>; never edit a bundle."),
        ("Entra: “credential unavailable” or browser does not open", "On SSH or headless machines use <code>entraDeviceCode</code>. For CLI credentials, sign in with <code>az login</code> first. <code>trek auth clear</code> resets saved sign-ins."),
        ("Linux: token cache error", "Install libsecret (and a keyring), use <code>entra.tokenCache: memory</code>, or set <code>allowUnencryptedTokenCache: true</code>."),
        ("Kerberos on macOS/Linux fails", "Run <code>kinit user@REALM</code> and check <code>klist</code>. On SQL Server, set <code>connectionProperties: { Server SPN: MSSQLSvc/host:1433 }</code> if the SPN differs; on PostgreSQL, check the server's <code>krbsrvname</code> (<code>Kerberos Service Name</code>)."),
        ("SQL Server: “column master key … cannot be changed”", "The database's CMK points to a different key path. Add a new CMK name and rotate; trek never rewrites CMK metadata."),
        ("macOS: “trek cannot be opened”", "Run <code>xattr -d com.apple.quarantine trek</code> once, or install the .NET tool."),
    ]
    rows = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in items)
    return doc("docs/troubleshooting/", "Troubleshooting", "Common messages and what to do about them.", f"""
<p>Start with:</p>
{sh('''trek doctor -e <environment> -v''')}
<p>It checks configuration, sign-in (Entra tokens included), the connection, server facts such as the database version, the journal and environment resources, and reports each separately, on every database.</p>
<p>Messages about one database (DELIMITER, <code>/</code> lines, psql commands, SQLite versions) are explained on that database's page: {link("docs/sqlserver/", "SQL Server")}, {link("docs/postgresql/", "PostgreSQL")}, {link("docs/mysql/", "MySQL")}, {link("docs/mariadb/", "MariaDB")}, {link("docs/oracle/", "Oracle")}, {link("docs/sqlite/", "SQLite")}.</p>
{rows}
<h2>Support</h2>
<p>Email <a href="mailto:support@lonebadger.tech">support@lonebadger.tech</a> or open an issue on <a href="https://github.com/lonebadger-tech/badger-trek/issues">GitHub</a>. Include <code>trek --version</code>, the command, and the output of <code>trek doctor</code>. Never send passwords or tokens.</p>
""")


def extending():
    return doc("docs/extending/", "Library and providers", "Use the engine from .NET code, or add another database.", f"""
<h2>Use the engine in an application</h2>
<p>The CLI is a thin layer over a .NET library. An application can migrate its own database at startup with the same plan, hashes and journal:</p>
{code('''using Badger.Trek.Core.Configuration;
using Badger.Trek.Core.Engine;
using Badger.Trek.Core.Project;
using Badger.Trek.Core.Providers;
using Badger.Trek.Providers.SqlServer;

var provider = new SqlServerProvider();
var environment = new DeploymentEnvironment
{
    Name = "prod",
    ConnectionString = configuration.GetConnectionString("App"),
    Ordering = OrderingPolicy.Strict,
};
var project = MigrationProject.Load(Path.Combine(AppContext.BaseDirectory, "db"), provider.Id, environment.Name);

await using var session = await provider.OpenSessionAsync(environment, SessionContext.Empty, cancellationToken);
var engine = new MigrationEngine(project, provider, environment, session, Actor.Current("my-app"));
var result = await engine.DeployAsync(new DeployOptions(), cancellationToken);''', "", "C#")}
<p>Pass a <code>SessionContext</code> with an <code>IAccessTokenProvider</code> for Entra ID (the CLI uses <code>EntraTokenProvider</code> from <code>Badger.Trek.Connectivity</code>). Register custom Always Encrypted key stores with <code>SqlServerProvider.RegisterKeyStoreProvider</code>.</p>

<h2>Architecture</h2>
{code('''Badger.Trek.Cli  ──►  Badger.Trek.Core  ◄──  Badger.Trek.Providers.SqlServer
                                    ▲
Badger.Trek.Connectivity ─────┘   Entra ID tokens, SSH tunnels, secrets (vendor-neutral)''')}
<p>The core holds the plan, hashing, the preprocessor and the engine, and references no database driver; a test fails the build if the engine, connectivity or CLI reference a vendor driver directly.</p>

<h2>Adding a database</h2>
<p>A provider implements <code>IDatabaseProvider</code>: sessions, batch splitting, linting, journal tables, a deploy lock, a schema fingerprint, and optionally environment resources. It must pass the shared conformance test suite. The engine, plan, certification, variables, Entra ID tokens and SSH tunnels work unchanged; the PostgreSQL provider was added this way without touching any of them. <a href="https://github.com/lonebadger-tech/badger-trek/blob/dev/docs/writing-a-provider.md">Writing a provider</a> walks through it, and <a href="https://github.com/lonebadger-tech/badger-trek/blob/dev/CONTRIBUTING.md">CONTRIBUTING.md</a> covers sending it upstream. </p>

<h2>Source</h2>
<p><a href="https://github.com/lonebadger-tech/badger-trek">github.com/lonebadger-tech/badger-trek</a> · <a href="{BASE}/license/">MIT license</a>. Contributions welcome.</p>
""")
