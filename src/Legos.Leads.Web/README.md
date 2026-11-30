# Legos.Leads.Web

Produto mínimo que aplica a captura de leads num site novo.

A recipe de setup `LeadCaptureSite` ("Site novo + Captura de Leads") fica em `Recipes/lead-capture.setup.recipe.json`. Ela roda a recipe `Blog` (tema e conteúdo base do Orchard Core) e, em seguida, a recipe `LeadCapture` do módulo `Legos.Leads`.

O módulo é quem carrega `LeadCapture`. Este projeto só referencia o bloco e oferece a recipe de setup. A documentação da captura (placeholders, SMTP, teste) está em `src/Legos.Leads/README.md`.

```bash
dotnet run --project src/Legos.Leads.Web
```

Abra http://localhost:5211, escolha **Site novo + Captura de Leads**, SQLite, e crie o usuário admin na tela. A senha não fica no repositório.
