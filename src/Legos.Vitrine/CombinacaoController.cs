using System.Text.Json.Nodes;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OrchardCore.Autoroute.Core.Indexes;
using OrchardCore.ContentManagement;
using OrchardCore.ContentManagement.Records;
using OrchardCore.DisplayManagement;
using OrchardCore.Entities;
using OrchardCore.Settings;
using YesSql;
using ISession = YesSql.ISession;

namespace Legos.Vitrine;

public sealed class CombinacaoController : Controller
{
    private static readonly string[] Prefixes =
    [
        "categoria", "preco", "ocasiao", "experiencia", "embalagem", "eco", "dieta", "horario", "comodidade"
    ];

    private readonly ISession _session;
    private readonly IContentManager _contentManager;
    private readonly IShapeFactory _shapes;
    private readonly ISiteService _siteService;

    public CombinacaoController(ISession session, IContentManager contentManager, IShapeFactory shapes, ISiteService siteService)
    {
        _session = session;
        _contentManager = contentManager;
        _shapes = shapes;
        _siteService = siteService;
    }

    [AllowAnonymous]
    [HttpGet("/bairro/{bairro}/{termo}")]
    public async Task<IActionResult> Index(string bairro, string termo)
    {
        var neighborhood = await FindByPathAsync("bairro/" + bairro);
        if (neighborhood == null)
        {
            return NotFound();
        }

        TermHit? other = null;
        foreach (var prefix in Prefixes)
        {
            other = await FindByPathAsync(prefix + "/" + termo);
            if (other != null)
            {
                break;
            }
        }

        if (other == null)
        {
            return NotFound();
        }

        var field = TermGraph.FieldForTermType(other.ContentType);
        if (field.Length == 0)
        {
            return NotFound();
        }

        var stores = await _session.Query<ContentItem, ContentItemIndex>(index =>
                index.ContentType == "Loja" && index.Published && index.Latest)
            .ListAsync();

        var matches = stores
            .Where(store => TermGraph.HasTerm(store, "Bairro", neighborhood.TermId) && TermGraph.HasTerm(store, field, other.TermId))
            .OrderByDescending(store => ChannelLinks.ReadDecimal(store.Content["Loja"]?["PesoNivel"]))
            .ThenBy(store => store.DisplayText, StringComparer.OrdinalIgnoreCase)
            .ToList();

        var minimo = (await _siteService.GetSiteSettingsAsync()).As<VitrineSettings>().MinimoLojasCombinacao;
        if (minimo < 1)
        {
            minimo = 3;
        }

        if (matches.Count < minimo)
        {
            return NotFound();
        }

        var cap = (int)ChannelLinks.ReadDecimal(neighborhood.Term["Bairro"]?["TetoDestaque"]);
        if (other.ContentType == "Categoria")
        {
            var categoryCap = (int)ChannelLinks.ReadDecimal(other.Term["Categoria"]?["TetoDestaque"]);
            if (categoryCap > 0)
            {
                cap = cap > 0 ? Math.Min(cap, categoryCap) : categoryCap;
            }
        }

        if (cap <= 0)
        {
            cap = 3;
        }

        dynamic shape = await _shapes.CreateAsync("VitrineCombinacao");
        shape.BairroNome = neighborhood.Name;
        shape.BairroPath = neighborhood.Path;
        shape.TermoNome = other.Name;
        shape.TermoPath = other.Path;
        shape.TermoTipo = other.ContentType;
        shape.CanonicalPath = "/bairro/" + bairro + "/" + termo;
        shape.Lojas = ApplyCap(matches, cap);
        return View((object)shape);
    }

    private async Task<TermHit?> FindByPathAsync(string path)
    {
        var row = await _session.QueryIndex<AutoroutePartIndex>(index => index.Path == path && index.Published == true)
            .FirstOrDefaultAsync();
        if (row == null)
        {
            return null;
        }

        var termId = string.IsNullOrEmpty(row.ContainedContentItemId) ? row.ContentItemId : row.ContainedContentItemId;
        var container = await _contentManager.GetAsync(row.ContentItemId);
        var term = TermGraph.Find(container?.Content["TaxonomyPart"]?["Terms"], termId);
        if (term == null)
        {
            return null;
        }

        return new TermHit(
            termId,
            term["DisplayText"]?.ToString() ?? path,
            term["ContentType"]?.ToString() ?? "",
            path,
            term);
    }

    private static List<ContentItem> ApplyCap(List<ContentItem> ordered, int cap)
    {
        var featured = new List<ContentItem>();
        var fundadora = new List<ContentItem>();
        var normal = new List<ContentItem>();
        var used = 0;
        foreach (var store in ordered)
        {
            var destaque = ChannelLinks.ReadBool(store.Content["Loja"]?["EmDestaque"]);
            var peso = ChannelLinks.ReadDecimal(store.Content["Loja"]?["PesoNivel"]);
            if (destaque && used < cap)
            {
                used++;
                featured.Add(store);
            }
            else if (!destaque && peso >= 20)
            {
                fundadora.Add(store);
            }
            else
            {
                normal.Add(store);
            }
        }

        featured.AddRange(fundadora);
        featured.AddRange(normal);
        return featured;
    }

    private sealed record TermHit(string TermId, string Name, string ContentType, string Path, JsonObject Term);
}
