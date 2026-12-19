using System.Text.RegularExpressions;
using Badger.Trek.Core.Providers;

namespace Badger.Trek.Core.Configuration;

/// <summary>
/// The part of a database a project owns, for databases shared by several projects:
/// <code>
/// scope:
///   include: [billing, dbo.Billing_*]   # nothing listed = everything
///   exclude: [billing.Import_*]
/// </code>
/// Patterns are matched against object names as 'trek diff-schema' shows them (schema.object; object alone on MySQL,
/// MariaDB and Oracle; main.object on SQLite), ignoring case; * is any run of characters and ? is one. A pattern also covers
/// everything under the name it matches: "billing" is the schema and every object in it, "dbo.Customer" the table
/// with its columns, indexes and constraints. The schema fingerprint (verify, diff-schema) and generated changes
/// (add --from-diff) see only what is in scope.
/// </summary>
public sealed class SchemaScope
{
    public static readonly SchemaScope Everything = new([], []);

    private readonly List<Regex> include;
    private readonly List<Regex> exclude;

    public SchemaScope(IEnumerable<string>? include, IEnumerable<string>? exclude)
    {
        Include = Clean(include);
        Exclude = Clean(exclude);
        this.include = Include.Select(Compile).ToList();
        this.exclude = Exclude.Select(Compile).ToList();
    }

    public IReadOnlyList<string> Include { get; }

    public IReadOnlyList<string> Exclude { get; }

    [System.Text.Json.Serialization.JsonIgnore]
    public bool IsEverything => Include.Count == 0 && Exclude.Count == 0;

    /// <summary>A canonical text of the scope, recorded with each schema snapshot; empty for <see cref="Everything"/>.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public string Identity => IsEverything
        ? string.Empty
        : $"include={string.Join(',', Include.Select(p => p.ToUpperInvariant()).Order(StringComparer.Ordinal))};exclude={string.Join(',', Exclude.Select(p => p.ToUpperInvariant()).Order(StringComparer.Ordinal))}";

    public bool Contains(string name) =>
        (include.Count == 0 || include.Any(p => p.IsMatch(name))) && !exclude.Any(p => p.IsMatch(name));

    /// <summary>The dump without the entries that are out of scope.</summary>
    public string Filter(ISchemaInspector inspector, string dump) =>
        IsEverything ? dump : string.Join('\n', inspector.Parse(dump).Where(e => Contains(e.Name)).Select(e => e.Text));

    public override string ToString() => IsEverything ? "everything" : Identity;

    private static List<string> Clean(IEnumerable<string>? patterns) =>
        (patterns ?? []).Select(p => p.Trim()).Where(p => p.Length > 0).Distinct(StringComparer.OrdinalIgnoreCase).ToList();

    private static Regex Compile(string pattern) =>
        new("^" + Regex.Escape(pattern).Replace(@"\*", ".*", StringComparison.Ordinal).Replace(@"\?", ".", StringComparison.Ordinal) + @"(\..*)?$",
            RegexOptions.IgnoreCase | RegexOptions.CultureInvariant | RegexOptions.Singleline);
}
