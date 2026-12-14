using Microsoft.Extensions.Localization;
using OrchardCore.Navigation;
using OrchardCore.Security.Permissions;

namespace Legos.Vitrine;

public static class VitrinePermissions
{
    public static readonly Permission ManageMetrics = new("ManageVitrineMetrics", "Ver métricas da vitrine");
}

public sealed class VitrinePermissionProvider : IPermissionProvider
{
    public Task<IEnumerable<Permission>> GetPermissionsAsync()
        => Task.FromResult<IEnumerable<Permission>>([VitrinePermissions.ManageMetrics]);

    public IEnumerable<PermissionStereotype> GetDefaultStereotypes() =>
    [
        new PermissionStereotype { Name = "Administrator", Permissions = [VitrinePermissions.ManageMetrics] },
        new PermissionStereotype { Name = "Moderador", Permissions = [VitrinePermissions.ManageMetrics] }
    ];
}

public sealed class VitrineAdminMenu : INavigationProvider
{
    private readonly IStringLocalizer S;

    public VitrineAdminMenu(IStringLocalizer<VitrineAdminMenu> localizer)
    {
        S = localizer;
    }

    public ValueTask BuildNavigationAsync(string name, NavigationBuilder builder)
    {
        if (!string.Equals(name, "admin", StringComparison.OrdinalIgnoreCase))
        {
            return ValueTask.CompletedTask;
        }

        builder.Add(S["Vitrine"], "40", item => item
            .Add(S["Métricas"], "0", sub => sub
                .Action("Index", "Metricas", new { area = "Legos.Vitrine" })
                .Permission(VitrinePermissions.ManageMetrics)
                .LocalNav()));

        return ValueTask.CompletedTask;
    }
}
