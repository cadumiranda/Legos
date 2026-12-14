using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OrchardCore.ContentManagement.Routing;

namespace Legos.Vitrine;

public sealed class BlogRssController : Controller
{
    private readonly IAutorouteEntries _entries;

    public BlogRssController(IAutorouteEntries entries)
    {
        _entries = entries;
    }

    [AllowAnonymous]
    [HttpGet("/blog/rss")]
    public async Task<IActionResult> Index()
    {
        var (found, entry) = await _entries.TryGetEntryByPathAsync("/blog");
        if (!found || string.IsNullOrEmpty(entry.ContentItemId))
        {
            return NotFound();
        }

        return Redirect($"/Contents/Lists/{entry.ContentItemId}/rss");
    }
}
