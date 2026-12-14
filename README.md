# Legos

Blocos reutilizáveis do Orchard Core e os produtos que juntam esses blocos num site.

Um **bloco** é uma class library, módulo do Orchard Core (`OrchardCore.Module.Targets`). A recipe do bloco fica na pasta `Recipes/` do projeto. Qualquer produto Web que referencia o bloco passa a enxergar essa recipe: no admin (Configuration > Recipes), depois que o módulo está disponível, e como passo de outra recipe (pelo nome).

Um **produto** é um projeto Web (`OrchardCore.Application.Cms.Targets`) com a recipe de **setup** na própria pasta `Recipes/`. Ele referencia só os blocos que usa. No setup, SQLite guarda o site em `App_Data/` (essa pasta não entra no git).

Stack: Orchard Core 3.0.1, .NET 10.

## O que tem hoje

| Projeto | Papel |
|---|---|
| `src/Legos.Leads` | Bloco. Recipe `LeadCapture` (formulário, lead, double opt-in). `issetuprecipe` é `false`: ela não monta um site sozinha. |
| `src/Legos.Leads.Web` | Produto pequeno. Recipe de setup `LeadCaptureSite` ("Site novo + Captura de Leads"): roda `Blog` e depois `LeadCapture`. |
| `src/Legos.PortalEditorial.Web` | Produto. Recipe de setup `PortalEditorial` ("Portal editorial"), o demo "Notícias do Livro". |
| `src/Legos.Vitrine` | Bloco. Recipe `Vitrine` (lojas, taxonomias, blog, papéis, métricas). `issetuprecipe` é `false`. |
| `src/Legos.PedeUmIfood.Web` | Produto. Recipe de setup `PedeUmIfood`: roda `Vitrine` e acrescenta o demo com lojas fictícias. |

A recipe de setup dos leads **não** fica dentro do módulo. Ela compõe o tema Blog com o bloco, então é um produto, não um tijolo reutilizável. Se ela fosse do módulo, todo site que referencie `Legos.Leads` ofereceria "Site novo + Captura de Leads" na tela de setup, inclusive um portal que já tem a recipe dele. O arquivo original continua intacto, em `src/Legos.Leads.Web/Recipes/lead-capture.setup.recipe.json`.

O portal não referencia `Legos.Leads`. A newsletter do portal (tipo Assinante, três formulários, double opt-in) já está dentro da recipe `PortalEditorial`. Ela parece com o bloco de leads, mas o conteúdo e os workflows são outros. Extrair isso para um bloco fica para um passo seguinte.

## Como rodar um produto

Na raiz do repositório:

```bash
dotnet build Legos.sln
dotnet run --project src/Legos.PortalEditorial.Web
```

Abra http://localhost:5111. Na tela de setup, escolha **Portal editorial**, banco **SQLite** (a connection string pode ficar vazia) e crie o usuário admin. A senha não fica no repositório.

O outro produto:

```bash
dotnet run --project src/Legos.Leads.Web
```

http://localhost:5211, recipe **Site novo + Captura de Leads**.

A vitrine:

```bash
dotnet run --project src/Legos.PedeUmIfood.Web
```

http://localhost:5311, recipe **Pede Um Ifood**. Placeholders e o que a recipe semeia estão em `src/Legos.PedeUmIfood.Web/README.md`.

`App_Data/` nasce ao lado do `.csproj` do produto (SQLite, logs, chaves do Data Protection). Apagar essa pasta volta o site para a tela de setup.

Antes de usar de verdade, troque os placeholders que já estão nas recipes: `admin@example.com`, `redacao@exemplo.com.br` e `https://example.com/TROCAR-link-do-conteudo`. O SMTP se configura em Configurações > E-mail; sem ele o cadastro continua sendo gravado e a falha de envio vai para o log.

## Como adicionar um bloco

1. Crie uma class library `net10.0`, por exemplo `src/Legos.Nome`.
2. Referencie o pacote `OrchardCore.Module.Targets` 3.0.1.
3. Coloque um `Manifest.cs` com `[assembly: Module(...)]` e um `Startup` (`StartupBase`), mesmo que vazio.
4. Coloque a recipe em `Recipes/alguma.recipe.json`. O arquivo precisa terminar em `.recipe.json`. O `OrchardCore.Module.Targets` embute essa pasta no assembly; o produto que referencia o projeto passa a encontrá-la em `Areas/Legos.Nome/Recipes`.
5. Se a recipe só complementa um site que já existe, deixe `"issetuprecipe": false`. Quem decide o setup é o produto.
6. Adicione o projeto à `Legos.sln` e uma `ProjectReference` em cada produto Web que for usar o bloco.

## Como adicionar um produto

1. Crie um projeto Web `net10.0`, por exemplo `src/Legos.Nome.Web`, no modelo de `Legos.PortalEditorial.Web` (`AddOrchardCms` e `UseOrchardCore`).
2. Referencie `OrchardCore.Application.Cms.Targets` 3.0.1. Esse pacote traz o CMS, o SQLite e os temas TheTheme, TheBlogTheme, TheAgencyTheme e TheComingSoonTheme.
3. Referencie os blocos que o produto usa.
4. Coloque a recipe de setup em `Recipes/`, com `"issetuprecipe": true`. Ela pode chamar outras recipes pelo nome, inclusive a de um bloco.
5. Adicione o projeto à `Legos.sln`.
6. Rode com `dotnet run --project src/Legos.Nome.Web` e conclua o setup no navegador.
