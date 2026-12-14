using System.Text.Json.Dynamic;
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

            var loja = ContentParts.Object(context.ContentItem, "Loja");
        if (loja == null)
        {
            return;
        }

        var manager = _services.GetRequiredService<IContentManager>();
        var termId = JsonNodes.Text(loja["Nivel"]?["TermContentItemIds"]?[0]);
        var taxonomyId = JsonNodes.Text(loja["Nivel"]?["TaxonomyContentItemId"]);
        if (!string.IsNullOrEmpty(termId) && !string.IsNullOrEmpty(taxonomyId))
        {
            var taxonomy = await manager.GetAsync(taxonomyId);
            var term = TermGraph.Find(taxonomy?.Content["TaxonomyPart"]?["Terms"], termId);
            var nivelNode = term?["Nivel"];
            loja["PesoNivel"] = new JsonObject { ["Value"] = ChannelLinks.ReadDecimal(nivelNode?["Peso"]) };
            loja["EmDestaque"] = new JsonObject { ["Value"] = ChannelLinks.ReadBool(nivelNode?["VagaDestaque"]) };
        }

        loja["TextoBusca"] = new JsonObject { ["Text"] = await SearchTextAsync(manager, loja) };
        context.ContentItem.Content["Loja"] = loja;
    }

    private static async Task<string> SearchTextAsync(IContentManager manager, JsonObject loja)
    {
        var names = new List<string>();
        foreach (var field in new[] { "Bairro", "Categorias", "FaixaPreco", "DatasFestivas", "Experiencias", "Embalagens", "Eco", "Dietas", "Horarios", "Comodidades" })
        {
            if (loja[field] is not JsonObject node)
            {
                continue;
            }

            var taxonomyId = node["TaxonomyContentItemId"]?.ToString();
            if (string.IsNullOrEmpty(taxonomyId))
            {
                continue;
            }

            var taxonomy = await manager.GetAsync(taxonomyId);
            foreach (var idNode in JsonNodes.Children(node["TermContentItemIds"]))
            {
                var term = TermGraph.Find(taxonomy?.Content["TaxonomyPart"]?["Terms"], JsonNodes.Text(idNode));
                var name = JsonNodes.Text(term?["DisplayText"]);
                if (name.Length > 0)
                {
                    names.Add(name);
                }
            }
        }

        return string.Join(' ', names);
    }

    public override async Task PublishedAsync(PublishContentContext context)
    {
        if (context.ContentItem.ContentType != "Taxonomy"
            || JsonNodes.Text(context.ContentItem.Content["TaxonomyPart"]?["TermContentType"]) != "Nivel")
        {
            return;
        }

        var session = _services.GetRequiredService<ISession>();
        var manager = _services.GetRequiredService<IContentManager>();
        var stores = await session.Query<ContentItem, ContentItemIndex>(index =>
                index.ContentType == "Loja" && index.Latest)
            .ListAsync();

        foreach (var store in stores)
        {
            if (!store.Published)
            {
                continue;
            }

            var loja = ContentParts.Object(store, "Loja");
            var termId = JsonNodes.Text(loja?["Nivel"]?["TermContentItemIds"]?[0]);
            if (loja == null || string.IsNullOrEmpty(termId))
            {
                continue;
            }

            var term = TermGraph.Find(context.ContentItem.Content["TaxonomyPart"]?["Terms"], termId);
            var nivelNode = term?["Nivel"];
            var peso = ChannelLinks.ReadDecimal(nivelNode?["Peso"]);
            var destaque = ChannelLinks.ReadBool(nivelNode?["VagaDestaque"]);
            var current = ChannelLinks.ReadDecimal(loja["PesoNivel"]);
            var currentFlag = ChannelLinks.ReadBool(loja["EmDestaque"]);
            if (current == peso && currentFlag == destaque)
            {
                continue;
            }

            loja["PesoNivel"] = new JsonObject { ["Value"] = peso };
            loja["EmDestaque"] = new JsonObject { ["Value"] = destaque };
            store.Content["Loja"] = loja;
            await manager.UpdateAsync(store);
            await manager.PublishAsync(store);
        }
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
                index.ContentType == "Loja" && index.Latest)
            .ListAsync();

        foreach (var store in stores)
        {
            if (!store.Published)
            {
                continue;
            }

            var loja = ContentParts.Object(store, "Loja");
            if (loja == null || !TryReadDate(loja["FimNivel"], out var end) || end.Date >= today)
            {
                continue;
            }

            var current = JsonNodes.Text(loja["Nivel"]?["TermContentItemIds"]?[0]);
            var target = JsonNodes.Text(loja["NivelAposExpirar"]?["TermContentItemIds"]?[0]);
            if (string.IsNullOrEmpty(target))
            {
                target = VitrineIds.NivelGratis;
            }

            if (string.Equals(current, target, StringComparison.Ordinal))
            {
                continue;
            }

            var taxonomyId = JsonNodes.Text(loja["Nivel"]?["TaxonomyContentItemId"]);
            if (string.IsNullOrEmpty(taxonomyId))
            {
                taxonomyId = JsonNodes.Text(loja["NivelAposExpirar"]?["TaxonomyContentItemId"]);
            }
            if (string.IsNullOrEmpty(taxonomyId))
            {
                continue;
            }

            loja["Nivel"] = new JsonObject
            {
                ["TaxonomyContentItemId"] = taxonomyId,
                ["TermContentItemIds"] = new JsonArray(target)
            };
            var taxonomy = await _contentManager.GetAsync(taxonomyId);
            if (taxonomy != null)
            {
                var term = TermGraph.Find(ContentParts.Object(taxonomy, "TaxonomyPart")?["Terms"], target);
                var nivelNode = term?["Nivel"];
                loja["PesoNivel"] = new JsonObject { ["Value"] = ChannelLinks.ReadDecimal(nivelNode?["Peso"]) };
                loja["EmDestaque"] = new JsonObject { ["Value"] = ChannelLinks.ReadBool(nivelNode?["VagaDestaque"]) };
            }
            store.Content["Loja"] = loja;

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

        if (value is JsonValue json)
        {
            if (json.TryGetValue<DateTime>(out var parsed))
            {
                date = parsed;
                return true;
            }

            if (json.TryGetValue<string>(out var text) && DateTime.TryParse(text, out parsed))
            {
                date = parsed;
                return true;
            }
        }

        return DateTime.TryParse(value.ToString().Trim('"'), out date);
    }

}

static class ContentParts
{
    public static JsonObject? Object(ContentItem store, string name)
    {
        object? node = store.Content[name];
        if (node is JsonDynamicObject dynamicObject)
        {
            return dynamicObject;
        }

        return node as JsonObject;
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
