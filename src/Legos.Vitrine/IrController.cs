using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using OrchardCore.ContentManagement;

namespace Legos.Vitrine;

public sealed class IrController : Controller
{
    private readonly IContentManager _contentManager;
    private readonly IClickTracker _tracker;

    public IrController(IContentManager contentManager, IClickTracker tracker)
    {
        _contentManager = contentManager;
        _tracker = tracker;
    }

    [AllowAnonymous]
    [HttpGet("/ir/{storeId}/{destination}")]
    public async Task<IActionResult> Index(string storeId, string destination)
    {
        var store = await _contentManager.GetAsync(storeId);
        if (store == null || store.ContentType != "Loja" || !store.Published)
        {
            return NotFound();
        }

        var channel = ChannelLinks.Find(store, destination);
        var target = channel == null ? null : ChannelLinks.RedirectUrl(channel);
        if (channel == null || target == null)
        {
            return NotFound();
        }

        await _tracker.RecordAsync(store.ContentItemId, "click", channel.Id, ClickOrigin.FromQuery(Request.Query, "direto"));
        return Redirect(target);
    }
}
