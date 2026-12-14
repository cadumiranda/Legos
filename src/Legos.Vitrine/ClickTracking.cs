using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Http;
using OrchardCore.Data.Migration;
using YesSql;
using YesSql.Indexes;
using YesSql.Sql;
using ISession = YesSql.ISession;

namespace Legos.Vitrine;

public sealed class ClickAggregate
{
    public string SubjectId { get; set; } = "";
    public string Day { get; set; } = "";
    public int Hour { get; set; }
    public string EventType { get; set; } = "";
    public string Destination { get; set; } = "";
    public string Origin { get; set; } = "";
    public int Count { get; set; }
}

public sealed class ClickAggregateIndex : MapIndex
{
    public string SubjectId { get; set; } = "";
    public string Day { get; set; } = "";
    public int Hour { get; set; }
    public string EventType { get; set; } = "";
    public string Destination { get; set; } = "";
    public string Origin { get; set; } = "";
    public int Count { get; set; }
}

public sealed class ClickAggregateIndexProvider : IndexProvider<ClickAggregate>
{
    public override void Describe(DescribeContext<ClickAggregate> context)
    {
        context.For<ClickAggregateIndex>()
            .Map(item => new ClickAggregateIndex
            {
                SubjectId = item.SubjectId,
                Day = item.Day,
                Hour = item.Hour,
                EventType = item.EventType,
                Destination = item.Destination,
                Origin = item.Origin,
                Count = item.Count
            });
    }
}

public sealed class Migrations : DataMigration
{
    public async Task<int> CreateAsync()
    {
        await SchemaBuilder.CreateMapIndexTableAsync<ClickAggregateIndex>(table => table
            .Column<string>(nameof(ClickAggregateIndex.SubjectId), column => column.WithLength(26))
            .Column<string>(nameof(ClickAggregateIndex.Day), column => column.WithLength(10))
            .Column<int>(nameof(ClickAggregateIndex.Hour))
            .Column<string>(nameof(ClickAggregateIndex.EventType), column => column.WithLength(16))
            .Column<string>(nameof(ClickAggregateIndex.Destination), column => column.WithLength(64))
            .Column<string>(nameof(ClickAggregateIndex.Origin), column => column.WithLength(180))
            .Column<int>(nameof(ClickAggregateIndex.Count)));

        await SchemaBuilder.AlterIndexTableAsync<ClickAggregateIndex>(table => table
            .CreateIndex(
                "IDX_ClickAggregate_Key",
                nameof(ClickAggregateIndex.SubjectId),
                nameof(ClickAggregateIndex.Day),
                nameof(ClickAggregateIndex.Hour),
                nameof(ClickAggregateIndex.EventType),
                nameof(ClickAggregateIndex.Destination),
                nameof(ClickAggregateIndex.Origin)));

        return 1;
    }
}

public static class ClickOrigin
{
    private static readonly HashSet<string> Allowed = new(StringComparer.OrdinalIgnoreCase)
    {
        "bairro", "categoria", "loja", "busca", "home", "blog", "termo"
    };

    private static readonly string[] UtmKeys = ["utm_source", "utm_medium", "utm_campaign", "utm_content"];
    private static readonly Regex Safe = new("^[a-zA-Z0-9_.:-]{1,40}$", RegexOptions.Compiled);

    public static string FromQuery(IQueryCollection query, string? fallback)
    {
        var origin = (query["origem"].FirstOrDefault() ?? fallback ?? "direto").Trim().ToLowerInvariant();
        if (!Allowed.Contains(origin))
        {
            origin = "direto";
        }

        var parts = new List<string> { origin };
        foreach (var key in UtmKeys)
        {
            var value = query[key].FirstOrDefault();
            if (string.IsNullOrWhiteSpace(value) || !Safe.IsMatch(value))
            {
                continue;
            }

            parts.Add(key + "=" + value);
        }

        var text = string.Join("|", parts);
        return text.Length <= 180 ? text : text[..180];
    }
}

public interface IClickTracker
{
    Task RecordAsync(string subjectId, string eventType, string destination, string origin);
    Task<IReadOnlyList<ClickAggregateIndex>> AllAsync();
}

public sealed class ClickTracker : IClickTracker
{
    private readonly ISession _session;

    public ClickTracker(ISession session)
    {
        _session = session;
    }

    public async Task RecordAsync(string subjectId, string eventType, string destination, string origin)
    {
        if (string.IsNullOrWhiteSpace(subjectId))
        {
            return;
        }

        var now = DateTime.UtcNow;
        var day = now.ToString("yyyy-MM-dd");
        var hour = now.Hour;
        destination ??= "";
        origin ??= "direto";

        var existing = await _session.Query<ClickAggregate, ClickAggregateIndex>(index =>
                index.SubjectId == subjectId
                && index.Day == day
                && index.Hour == hour
                && index.EventType == eventType
                && index.Destination == destination
                && index.Origin == origin)
            .FirstOrDefaultAsync();

        if (existing == null)
        {
            await _session.SaveAsync(new ClickAggregate
            {
                SubjectId = subjectId,
                Day = day,
                Hour = hour,
                EventType = eventType,
                Destination = destination,
                Origin = origin,
                Count = 1
            });
            return;
        }

        existing.Count++;
        await _session.SaveAsync(existing);
    }

    public async Task<IReadOnlyList<ClickAggregateIndex>> AllAsync()
        => (await _session.QueryIndex<ClickAggregateIndex>().ListAsync()).ToList();
}
