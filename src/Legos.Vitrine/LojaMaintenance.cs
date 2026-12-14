using System.Text.Json.Nodes;
using Microsoft.Extensions.DependencyInjection;
using OrchardCore.ContentManagement;
using OrchardCore.ContentManagement.Handlers;
using OrchardCore.ContentManagement.Records;
using YesSql;

namespace Legos.Vitrine;

public sealed class LevelWeightHandler : ContentHandlerBase
{
    private readonly IServiceProvider _services;

    public LevelWeightHandler(IServiceProvider services)
    {
        _services = services;
    }

    public override async Task PublishingAsync(PublishContentContext context)
    {
        if (context.ContentItem.ContentType != "Loja")
        {
            return;
        }

        var loja = context.ContentItem.Content["Loja"] as JsonObject;
        var nivel = loja?["Nivel"] as JsonObject;
        var termId = nivel?["TermContentItemIds"]?[0]?.ToString();
        var taxonomyId = nivel?["TaxonomyContentItemId"]?.ToString();
        if (loja == null || string.IsNullOrEmpty(termId) || string.IsNullOrEmpty(taxonomyId))
        {
            return;
        }

        var taxonomy = await _services.GetRequiredService<IContentManager>().GetAsync(taxonomyId);
        var term = TermGraph.Find(taxonomy?.Content["TaxonomyPart"]?["Terms"], termId);
        var peso = term == null ? 0 : ChannelLinks.ReadDecimal(term["Nivel"]?["Peso"]);
        var destaque = term != null && ChannelLinks.ReadBool(term["Nivel"]?["VagaDestaque"]);
        loja["PesoNivel"] = new JsonObject { ["Value"] = peso };
        loja["EmDestaque"] = new JsonObject { ["Value"] = destaque };
    }
}

public sealed class LevelExpiryService
{
    private readonly ISession _session;
    private readonly IContentManager _contentManager;

    public LevelExpiryService(ISession session, IContentManager contentManager)
    {
        _session = session;
        _contentManager = contentManager;
    }

    public async Task<int> ExpireAsync()
    {
        var today = DateTime.UtcNow.Date;
        var changed = 0;
        var stores = await _session.Query<ContentItem, ContentItemIndex>(index =>
                index.ContentType == "Loja" && index.Published && index.Latest)
            .ListAsync();

        foreach (var store in stores)
        {
            var loja = store.Content["Loja"] as JsonObject;
            if (loja == null || !TryReadDate(loja["FimNivel"], out var end) || end.Date >= today)
            {
                continue;
            }

            var current = loja["Nivel"]?["TermContentItemIds"]?[0]?.ToString();
            var target = loja["NivelAposExpirar"]?["TermContentItemIds"]?[0]?.ToString();
            if (string.IsNullOrEmpty(target))
            {
                target = VitrineIds.NivelGratis;
            }

            if (string.Equals(current, target, StringComparison.Ordinal))
            {
                continue;
            }

            var taxonomyId = loja["Nivel"]?["TaxonomyContentItemId"]?.ToString()
                ?? loja["NivelAposExpirar"]?["TaxonomyContentItemId"]?.ToString();
            if (string.IsNullOrEmpty(taxonomyId))
            {
                continue;
            }

            loja["Nivel"] = new JsonObject
            {
                ["TaxonomyContentItemId"] = taxonomyId,
                ["TermContentItemIds"] = new JsonArray(target)
            };

            await _contentManager.UpdateAsync(store);
            await _contentManager.PublishAsync(store);
            changed++;
        }

        return changed;
    }

    private static bool TryReadDate(JsonNode? field, out DateTime date)
    {
        date = default;
        var value = field?["Value"];
        if (value == null)
        {
            return false;
        }

        if (value is JsonValue json && json.TryGetValue<DateTime>(out var parsed))
        {
            date = parsed;
            return true;
        }

        return DateTime.TryParse(value.ToString(), out date);
    }
}

public static class JsonNodes
{
    public static IEnumerable<JsonNode> Children(JsonNode? node)
    {
        if (node == null || node is JsonValue)
        {
            yield break;
        }

        if (node is JsonArray array)
        {
            foreach (var child in array)
            {
                if (child != null)
                {
                    yield return child;
                }
            }

            yield break;
        }

        if (node is not System.Collections.IEnumerable enumerable)
        {
            yield break;
        }

        foreach (var child in enumerable)
        {
            switch (child)
            {
                case JsonNode json:
                    yield return json;
                    break;
                case string text:
                    yield return JsonValue.Create(text)!;
                    break;
            }
        }
    }

    public static string Text(JsonNode? node)
    {
        if (node is JsonValue value && value.TryGetValue<string>(out var text))
        {
            return text;
        }

        return node?.ToString()?.Trim('"') ?? "";
    }
}

public static class TermGraph
{
    public static JsonObject? Find(JsonNode? terms, string id)
    {
        foreach (var node in JsonNodes.Children(terms))
        {
            if (node is not JsonObject term)
            {
                continue;
            }

            if (JsonNodes.Text(term["ContentItemId"]) == id)
            {
                return term;
            }

            var child = Find(term["Terms"], id);
            if (child != null)
            {
                return child;
            }
        }

        return null;
    }

    public static bool HasTerm(ContentItem item, string field, string termId)
    {
        foreach (var node in JsonNodes.Children(item.Content["Loja"]?[field]?["TermContentItemIds"]))
        {
            if (JsonNodes.Text(node) == termId)
            {
                return true;
            }
        }

        return false;
    }

    public static string FieldForTermType(string contentType) => contentType switch
    {
        "Bairro" => "Bairro",
        "Categoria" => "Categorias",
        "FaixaPreco" => "FaixaPreco",
        "DataFestiva" => "DatasFestivas",
        "Experiencia" => "Experiencias",
        "Embalagem" => "Embalagens",
        "Eco" => "Eco",
        "Dieta" => "Dietas",
        "HorarioRefeicao" => "Horarios",
        "Comodidade" => "Comodidades",
        _ => ""
    };
}
