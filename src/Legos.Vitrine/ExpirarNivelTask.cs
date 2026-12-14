using Microsoft.Extensions.Localization;
using OrchardCore.Workflows.Abstractions.Models;
using OrchardCore.Workflows.Activities;
using OrchardCore.Workflows.Display;
using OrchardCore.Workflows.Models;

namespace Legos.Vitrine;

public sealed class ExpirarNivelTask : TaskActivity<ExpirarNivelTask>
{
    private readonly LevelExpiryService _expiry;
    private readonly IStringLocalizer S;

    public ExpirarNivelTask(LevelExpiryService expiry, IStringLocalizer<ExpirarNivelTask> localizer)
    {
        _expiry = expiry;
        S = localizer;
    }

    public override string Name => nameof(ExpirarNivelTask);

    public override LocalizedString DisplayText => S["Expirar nível da loja"];

    public override LocalizedString Category => S["Conteúdo"];

    public override IEnumerable<Outcome> GetPossibleOutcomes(WorkflowExecutionContext workflowContext, ActivityContext activityContext)
        => Outcomes(S["Done"]);

    public override async Task<ActivityExecutionResult> ExecuteAsync(WorkflowExecutionContext workflowContext, ActivityContext activityContext)
    {
        workflowContext.LastResult = await _expiry.ExpireAsync();
        return Outcomes("Done");
    }
}

public sealed class ExpirarNivelTaskViewModel
{
}

public sealed class ExpirarNivelTaskDisplayDriver : ActivityDisplayDriver<ExpirarNivelTask, ExpirarNivelTaskViewModel>
{
    protected override void EditActivity(ExpirarNivelTask activity, ExpirarNivelTaskViewModel model)
    {
    }

    protected override void UpdateActivity(ExpirarNivelTaskViewModel model, ExpirarNivelTask activity)
    {
    }
}
