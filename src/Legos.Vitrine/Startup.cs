using Microsoft.Extensions.DependencyInjection;
using OrchardCore.ContentManagement.Display.ContentDisplay;
using OrchardCore.ContentManagement.Handlers;
using OrchardCore.Data.Migration;
using OrchardCore.DisplayManagement.Handlers;
using OrchardCore.Modules;
using OrchardCore.Navigation;
using OrchardCore.Security.Permissions;
using OrchardCore.Settings;
using OrchardCore.Workflows.Helpers;
using YesSql.Indexes;

namespace Legos.Vitrine;

public sealed class Startup : StartupBase
{
    public override void ConfigureServices(IServiceCollection services)
    {
        services.AddDataMigration<Migrations>();
        services.AddSingleton<IIndexProvider, ClickAggregateIndexProvider>();
        services.AddScoped<IClickTracker, ClickTracker>();
        services.AddScoped<LevelExpiryService>();
        services.AddScoped<IContentHandler, LevelWeightHandler>();
        services.AddScoped<IContentDisplayHandler, VitrineDisplayHandler>();
        services.AddActivity<ExpirarNivelTask, ExpirarNivelTaskDisplayDriver>();
        services.AddScoped<IDisplayDriver<ISite>, VitrineSettingsDisplayDriver>();
        services.AddScoped<IPermissionProvider, VitrinePermissionProvider>();
        services.AddScoped<INavigationProvider, VitrineAdminMenu>();
    }
}
