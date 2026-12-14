using OrchardCore.DisplayManagement.Entities;
using OrchardCore.DisplayManagement.Handlers;
using OrchardCore.DisplayManagement.Views;
using OrchardCore.Settings;

namespace Legos.Vitrine;

public class VitrineSettings
{
    public int MinimoLojasCombinacao { get; set; } = 3;
}

public sealed class VitrineSettingsViewModel
{
    public int MinimoLojasCombinacao { get; set; } = 3;
}

public sealed class VitrineSettingsDisplayDriver : SiteDisplayDriver<VitrineSettings>
{
    protected override string SettingsGroupId => "vitrine";

    public override IDisplayResult Edit(ISite site, VitrineSettings section, BuildEditorContext context)
    {
        return Initialize<VitrineSettingsViewModel>("VitrineSettings_Edit", model =>
        {
            model.MinimoLojasCombinacao = section.MinimoLojasCombinacao < 1 ? 3 : section.MinimoLojasCombinacao;
        }).Location("Content:1").OnGroup(SettingsGroupId);
    }

    public override async Task<IDisplayResult> UpdateAsync(ISite site, VitrineSettings section, UpdateEditorContext context)
    {
        var model = new VitrineSettingsViewModel();
        await context.Updater.TryUpdateModelAsync(model, Prefix);
        section.MinimoLojasCombinacao = model.MinimoLojasCombinacao < 1 ? 3 : model.MinimoLojasCombinacao;
        return Edit(site, section, context);
    }
}
