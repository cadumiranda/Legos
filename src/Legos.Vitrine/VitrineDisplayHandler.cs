using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.DependencyInjection;
using OrchardCore.ContentManagement;
using OrchardCore.ContentManagement.Display.ContentDisplay;
using OrchardCore.DisplayManagement.Handlers;
using YesSql;
using ISession = YesSql.ISession;

namespace Legos.Vitrine;

public sealed class VitrineDisplayHandler : IContentDisplayHandler
{
    private readonly IHttpContextAccessor _http;

    public VitrineDisplayHandler(IHttpContextAccessor http)
    {
        _http = http;
    }

    public Task BuildDisplayAsync(ContentItem contentItem, BuildDisplayContext context)
    {
        if (!string.Equals(context.DisplayType, "Detail", StringComparison.OrdinalIgnoreCase) || !contentItem.Published)
        {
            return Task.CompletedTask;
        }

        var http = _http.HttpContext;
        if (http == null || http.Request.Path.StartsWithSegments("/Admin"))
        {
            return Task.CompletedTask;
        }

        var key = "vitrine-hit-" + contentItem.ContentItemId;
        if (http.Items.ContainsKey(key))
        {
            return Task.CompletedTask;
        }

        var eventType = contentItem.ContentType == "Loja"
            ? "view"
            : contentItem.ContentType == "BlogPost" ? "post_view" : null;
        if (eventType == null)
        {
            return Task.CompletedTask;
        }

        http.Items[key] = true;
        var subjectId = contentItem.ContentItemId;
        var origin = ClickOrigin.FromQuery(http.Request.Query, "direto");
        var scopes = http.RequestServices.GetRequiredService<IServiceScopeFactory>();
        http.Response.OnCompleted(async () =>
        {
            await using var scope = scopes.CreateAsyncScope();
            var tracker = scope.ServiceProvider.GetRequiredService<IClickTracker>();
            await tracker.RecordAsync(subjectId, eventType, "", origin);
            await scope.ServiceProvider.GetRequiredService<ISession>().SaveChangesAsync();
        });
        return Task.CompletedTask;
    }

    public Task BuildEditorAsync(ContentItem contentItem, BuildEditorContext context) => Task.CompletedTask;

    public Task UpdateEditorAsync(ContentItem contentItem, UpdateEditorContext context) => Task.CompletedTask;
}
