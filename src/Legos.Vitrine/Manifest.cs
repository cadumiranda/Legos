using OrchardCore.Modules.Manifest;

[assembly: Module(
    Name = "Legos Vitrine",
    Author = "Legos",
    Version = "1.0.0",
    Description = "Vitrine genérica de lojas: modelo, taxonomias, blog, métricas agregadas e redirect de canais. A recipe Vitrine fica em Recipes/.",
    Category = "Content",
    Dependencies = new[]
    {
        "OrchardCore.Contents",
        "OrchardCore.ContentFields",
        "OrchardCore.Taxonomies",
        "OrchardCore.Autoroute",
        "OrchardCore.Workflows",
        "OrchardCore.Media",
        "OrchardCore.Spatial"
    }
)]
