using System.Text;
using System.Text.Json.Nodes;
using OrchardCore.ContentManagement;

namespace Legos.Vitrine;

public static class ChannelLinks
{
    public sealed record Channel(string Id, string Type, string Label, string Raw, bool Primary, int Order);

    public static IReadOnlyList<Channel> Visible(ContentItem store)
    {
        var list = new List<Channel>();
        foreach (var node in JsonNodes.Children(store.Content["Canais"]?["ContentItems"]))
        {
            if (node is not JsonObject item)
            {
                continue;
            }

            var part = item["CanalDePedido"] as JsonObject;
            var raw = ReadText(part?["Url"]).Trim();
            var type = ReadText(part?["Tipo"]).Trim().ToLowerInvariant();
            if (part == null || !ReadBool(part["Ativo"]) || raw.Length == 0 || type.Length == 0 || RedirectUrl(type, raw) == null)
            {
                continue;
            }

            var custom = ReadText(part["TextoBotao"]).Trim();
            list.Add(new Channel(
                item["ContentItemId"]?.ToString() ?? "",
                type,
                custom.Length > 0 ? custom : LabelFor(type),
                raw,
                ReadBool(part["Principal"]),
                (int)ReadDecimal(part["Ordem"])));
        }

        return list
            .Where(channel => channel.Id.Length > 0)
            .OrderByDescending(channel => channel.Primary)
            .ThenBy(channel => channel.Order)
            .ThenBy(channel => channel.Label, StringComparer.OrdinalIgnoreCase)
            .ToList();
    }

    public static Channel? Find(ContentItem store, string destination)
    {
        var visible = Visible(store);
        var match = visible.FirstOrDefault(channel => string.Equals(channel.Id, destination, StringComparison.OrdinalIgnoreCase));
        if (match != null)
        {
            return match;
        }

        var typed = visible.Where(channel => string.Equals(channel.Type, destination, StringComparison.OrdinalIgnoreCase)).ToList();
        return typed.FirstOrDefault(channel => channel.Primary) ?? typed.FirstOrDefault();
    }

    public static string? RedirectUrl(Channel channel) => RedirectUrl(channel.Type, channel.Raw);

    public static string LabelFor(string type) => type.ToLowerInvariant() switch
    {
        "ifood" => "iFood",
        "99food" => "99Food",
        "keeta" => "Keeta",
        "site" => "Site",
        "whatsapp" => "WhatsApp",
        "telefone" => "Telefone",
        _ => type
    };

    public static string? RedirectUrl(string type, string raw)
    {
        var normalized = type.Trim().ToLowerInvariant();
        if (normalized == "whatsapp")
        {
            return WhatsAppUrl(raw);
        }

        if (normalized == "telefone")
        {
            return TelUrl(raw);
        }

        return HttpUrl(raw);
    }

    public static string? WhatsAppUrl(string raw)
    {
        var digits = Digits(raw);
        if (digits.Length is 10 or 11)
        {
            digits = "55" + digits;
        }

        if (digits.Length is < 10 or > 15)
        {
            return null;
        }

        return "https://wa.me/" + digits;
    }

    public static string? TelUrl(string raw)
    {
        var digits = Digits(raw);
        if (digits.Length is 10 or 11)
        {
            digits = "55" + digits;
        }

        if (digits.Length is < 10 or > 15)
        {
            return null;
        }

        return "tel:+" + digits;
    }

    public static string? HttpUrl(string raw)
    {
        if (!Uri.TryCreate(raw.Trim(), UriKind.Absolute, out var uri))
        {
            return null;
        }

        if (uri.Scheme != Uri.UriSchemeHttp && uri.Scheme != Uri.UriSchemeHttps)
        {
            return null;
        }

        return uri.AbsoluteUri;
    }

    private static string Digits(string value)
    {
        var builder = new StringBuilder(value.Length);
        foreach (var character in value)
        {
            if (character is >= '0' and <= '9')
            {
                builder.Append(character);
            }
        }

        return builder.ToString();
    }

    public static bool ReadBool(JsonNode? field)
    {
        var value = field?["Value"] ?? field;
        if (value == null)
        {
            return false;
        }

        if (value is JsonValue json)
        {
            if (json.TryGetValue<bool>(out var boolean))
            {
                return boolean;
            }

            if (json.TryGetValue<string>(out var text))
            {
                return text.Equals("true", StringComparison.OrdinalIgnoreCase);
            }
        }

        return string.Equals(value.ToString(), "true", StringComparison.OrdinalIgnoreCase);
    }

    public static decimal ReadDecimal(JsonNode? field)
    {
        var value = field?["Value"] ?? field;
        if (value == null)
        {
            return 0;
        }

        if (value is JsonValue json)
        {
            if (json.TryGetValue<decimal>(out var number))
            {
                return number;
            }

            if (json.TryGetValue<double>(out var floating))
            {
                return (decimal)floating;
            }

            if (json.TryGetValue<int>(out var integer))
            {
                return integer;
            }
        }

        return decimal.TryParse(value.ToString(), System.Globalization.NumberStyles.Any, System.Globalization.CultureInfo.InvariantCulture, out var parsed)
            ? parsed
            : 0;
    }

    public static string ReadText(JsonNode? field)
    {
        var value = field?["Text"] ?? field?["Value"] ?? field;
        return value?.ToString() ?? "";
    }
}
