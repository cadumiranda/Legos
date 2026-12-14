using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OrchardCore.Admin;
using OrchardCore.ContentManagement;
using OrchardCore.ContentManagement.Records;
using YesSql;
using ISession = YesSql.ISession;

namespace Legos.Vitrine;

public sealed class MetricasController : Controller
{
    private readonly IClickTracker _tracker;
    private readonly ISession _session;
    private readonly IContentManager _contentManager;
    private readonly IAuthorizationService _authorization;
    private readonly LevelExpiryService _expiry;

    public MetricasController(IClickTracker tracker, ISession session, IContentManager contentManager, IAuthorizationService authorization, LevelExpiryService expiry)
    {
        _tracker = tracker;
        _session = session;
        _contentManager = contentManager;
        _authorization = authorization;
        _expiry = expiry;
    }

    [Admin("Vitrine/Metricas", "VitrineMetricas")]
    public async Task<IActionResult> Index(string? mes)
    {
        if (!await _authorization.AuthorizeAsync(User, VitrinePermissions.ManageMetrics))
        {
            return Forbid();
        }

        var month = string.IsNullOrWhiteSpace(mes) ? DateTime.UtcNow.ToString("yyyy-MM") : mes.Trim();
        var rows = (await _tracker.AllAsync()).Where(row => row.Day.StartsWith(month, StringComparison.Ordinal)).ToList();
        var stores = (await _session.Query<ContentItem, ContentItemIndex>(index => index.ContentType == "Loja" && index.Latest).ListAsync()).ToList();
        var posts = (await _session.Query<ContentItem, ContentItemIndex>(index => index.ContentType == "BlogPost" && index.Latest).ListAsync()).ToList();
        var storeById = stores.ToDictionary(store => store.ContentItemId);
        var postById = posts.ToDictionary(post => post.ContentItemId);
        var nivelNames = new Dictionary<string, string>();
        foreach (var store in stores)
        {
            nivelNames[store.ContentItemId] = await NivelNomeAsync(store);
        }

        var model = new MetricasViewModel
        {
            Mes = month,
            Lojas = stores.Where(store => store.Published).Select(store =>
            {
                var mine = rows.Where(row => row.SubjectId == store.ContentItemId).ToList();
                var clicks = mine.Where(row => row.EventType == "click").ToList();
                return new LojaLinha
                {
                    Nome = store.DisplayText,
                    Nivel = nivelNames[store.ContentItemId],
                    Visitas = mine.Where(row => row.EventType == "view").Sum(row => row.Count),
                    Cliques = clicks.Sum(row => row.Count),
                    PorCanal = clicks.GroupBy(row => ChannelType(store, row.Destination))
                        .Select(group => new Contagem { Nome = group.Key, Total = group.Sum(row => row.Count) })
                        .OrderByDescending(item => item.Total)
                        .ToList()
                };
            }).OrderByDescending(item => item.Cliques).ThenBy(item => item.Nome).ToList(),
            CliquesPorCanal = rows.Where(row => row.EventType == "click")
                .GroupBy(row => storeById.TryGetValue(row.SubjectId, out var store) ? ChannelType(store, row.Destination) : "outro")
                .Select(group => new Contagem { Nome = group.Key, Total = group.Sum(row => row.Count) })
                .OrderByDescending(item => item.Total).ToList(),
            LojasPorNivel = stores.Where(store => store.Published)
                .GroupBy(store => nivelNames[store.ContentItemId])
                .Select(group => new Contagem { Nome = group.Key, Total = group.Count() })
                .OrderByDescending(item => item.Total).ToList(),
            CliquesPorNivel = rows.Where(row => row.EventType == "click")
                .GroupBy(row => storeById.TryGetValue(row.SubjectId, out var store) ? nivelNames[store.ContentItemId] : "—")
                .Select(group => new Contagem { Nome = group.Key, Total = group.Sum(row => row.Count) })
                .OrderByDescending(item => item.Total).ToList(),
            Posts = rows.Where(row => row.EventType == "post_view")
                .GroupBy(row => row.SubjectId)
                .Select(group => new PostLinha
                {
                    Nome = postById.TryGetValue(group.Key, out var post) ? post.DisplayText : group.Key,
                    Visitas = group.Sum(row => row.Count)
                })
                .OrderByDescending(item => item.Visitas).ToList(),
            CliquesBlog = rows.Where(row => row.EventType == "click" && row.Origin.StartsWith("blog", StringComparison.Ordinal))
                .GroupBy(row => Utm(row.Origin, "utm_content") + " · " + (storeById.TryGetValue(row.SubjectId, out var store) ? ChannelType(store, row.Destination) : "canal"))
                .Select(group => new Contagem { Nome = group.Key, Total = group.Sum(row => row.Count) })
                .OrderByDescending(item => item.Total).ToList()
        };

        return View(model);
    }

    [Admin("Vitrine/Metricas/Expirar", "VitrineMetricasExpirar")]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Expirar()
    {
        if (!await _authorization.AuthorizeAsync(User, VitrinePermissions.ManageMetrics))
        {
            return Forbid();
        }

        TempData["Expirados"] = await _expiry.ExpireAsync();
        return RedirectToAction(nameof(Index));
    }

    private async Task<string> NivelNomeAsync(ContentItem store)
    {
        var termId = store.Content["Loja"]?["Nivel"]?["TermContentItemIds"]?[0]?.ToString();
        var taxonomyId = store.Content["Loja"]?["Nivel"]?["TaxonomyContentItemId"]?.ToString();
        if (string.IsNullOrEmpty(termId) || string.IsNullOrEmpty(taxonomyId))
        {
            return "Sem nível";
        }

        var taxonomy = await _contentManager.GetAsync(taxonomyId);
        return TermGraph.Find(taxonomy?.Content["TaxonomyPart"]?["Terms"], termId)?["DisplayText"]?.ToString() ?? "Sem nível";
    }

    private static string ChannelType(ContentItem store, string channelId)
    {
        var channel = ChannelLinks.Visible(store).FirstOrDefault(item => item.Id == channelId) ?? ChannelLinks.Find(store, channelId);
        return channel == null ? "canal" : ChannelLinks.LabelFor(channel.Type);
    }

    private static string Utm(string origin, string key)
    {
        foreach (var part in origin.Split('|'))
        {
            if (part.StartsWith(key + "=", StringComparison.Ordinal))
            {
                return part[(key.Length + 1)..];
            }
        }

        return "blog";
    }
}

public sealed class MetricasViewModel
{
    public string Mes { get; set; } = "";
    public IReadOnlyList<LojaLinha> Lojas { get; set; } = [];
    public IReadOnlyList<Contagem> CliquesPorCanal { get; set; } = [];
    public IReadOnlyList<Contagem> LojasPorNivel { get; set; } = [];
    public IReadOnlyList<Contagem> CliquesPorNivel { get; set; } = [];
    public IReadOnlyList<PostLinha> Posts { get; set; } = [];
    public IReadOnlyList<Contagem> CliquesBlog { get; set; } = [];
}

public sealed class LojaLinha
{
    public string Nome { get; set; } = "";
    public string Nivel { get; set; } = "";
    public int Visitas { get; set; }
    public int Cliques { get; set; }
    public IReadOnlyList<Contagem> PorCanal { get; set; } = [];
}

public sealed class PostLinha
{
    public string Nome { get; set; } = "";
    public int Visitas { get; set; }
}

public sealed class Contagem
{
    public string Nome { get; set; } = "";
    public int Total { get; set; }
}
