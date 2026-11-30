# Captura de Leads com double opt-in (Orchard Core, só recursos nativos)

Testado no Orchard Core **3.0.1** (versão estável atual, .NET 10). Nenhum módulo C# de regra de negócio: só Forms, Workflows, Email, Content Types, Autoroute, Html e Flows. O projeto `Legos.Leads` existe para o Orchard Core achar a recipe; o `Startup` não registra serviço.

## Neste repositório

| Caminho | Para quê |
|---|---|
| `src/Legos.Leads/Recipes/lead-capture.recipe.json` | A recipe do bloco (`LeadCapture`). Importável num site que já existe. `issetuprecipe` é `false`. |
| `src/Legos.Leads.Web/Recipes/lead-capture.setup.recipe.json` | Recipe de **setup** do produto (`LeadCaptureSite`): roda a recipe `Blog` e depois a `LeadCapture`. |

A recipe de setup fica no projeto Web, não no módulo. Ela escolhe o tema Blog e chama o bloco; isso é um produto. O módulo só entrega `LeadCapture`, para qualquer Web que referencie `Legos.Leads`.

## O que a recipe cria

- **Tipo `LandingPage`** (Página de captura): Title, Autoroute, HtmlBody e Flow.
- **Tipo `Lead`**: campos Nome, E-mail e Status (lista: Pendente/Confirmado). Fica em **rascunho**, então não tem URL pública e só aparece no admin (Conteúdo > Itens de conteúdo > Lead).
- **3 páginas**:
  - `/inscreva-se`: formulário público (nome opcional, e-mail obrigatório, antiforgery ligado).
  - `/verifique-seu-email`: "enviamos um e-mail de confirmação".
  - `/conteudo-liberado`: página com o link do conteúdo.
- **Workflow "Lead - Captura"**, disparado pelo POST do formulário:
  1. `HttpRequestEvent` (POST, valida o antiforgery token)
  2. `BindModelStateTask`
  3. `ValidateFormFieldTask` (e-mail obrigatório)
  4. `ScriptTask` (formato do e-mail via regex), `AddModelValidationErrorTask` se inválido
  5. `ValidateFormTask`. Se for inválido, `HttpRedirectToFormLocationTask` volta ao formulário com as mensagens de erro e o valor digitado.
  6. `CreateContentTask` cria o Lead com Status **Pendente**. A correlação do workflow passa a ser o ID do Lead.
  7. `ScriptTask` gera o link de confirmação com `absoluteUrl(signalUrl('confirmar-lead'))`: um token criptografado que guarda o ID do Lead e vale 7 dias.
  8. `EmailTask` manda o aviso ao administrador.
  9. `EmailTask` manda ao lead o e-mail de confirmação, em HTML e texto.
  10. `HttpRedirectTask` leva para `/verifique-seu-email`.

  Se um e-mail falhar, o lead continua salvo, o visitante é redirecionado normalmente e um `LogTask` grava o erro no log.
- **Workflow "Lead - Confirmação"**, que começa com um `SignalEvent` ("confirmar-lead") quando o lead clica no link:
  1. `UpdateContentTask` em `correlationId()` (o ID do Lead) muda o Status para **Confirmado**.
  2. `HttpRedirectTask` leva para `/conteudo-liberado`.

### Por que dois workflows com signal

O link do e-mail é um **signal URL nativo** (`/workflows/Trigger?token=...`). O token é criptografado pelo Data Protection do site, carrega o ID do Lead e expira em 7 dias. Não dá para adivinhar nem trocar por outro lead.

A confirmação é um workflow separado, que **começa** com o signal. Assim nenhuma instância de workflow fica parada esperando o clique: o banco não acumula instâncias. Clicar de novo no link também funciona: ele confirma de novo e redireciona para a página do conteúdo.

## Antes de importar: troque os placeholders

1. **E-mail do administrador**: procure `admin@example.com` no JSON. Depois de importar, também dá para trocar em Workflows > "Lead - Captura" > atividade "E-mail para o administrador" > Recipients.
2. **Link do conteúdo**: procure `https://example.com/TROCAR-link-do-conteudo`. Depois de importar, também dá para editar a página "Conteúdo liberado".
3. Se quiser, mude os textos das páginas e dos e-mails (tudo em pt-BR no JSON).

## Como importar

### A) Num site que já existe (recomendado)
Admin > **Configuration > Import/Export > Package Import**: envie o `lead-capture.recipe.json`. Outra opção é **JSON Import** e colar o conteúdo do arquivo.
A feature **Deployment** precisa estar ligada (as recipes Blog, Agency e SaaS já ligam).
Pode importar de novo quantas vezes quiser: os IDs são fixos, então ele atualiza em vez de duplicar.

> Observação: colocar o arquivo na pasta `Recipes/` do projeto Web **não** faz ele aparecer em Admin > Configuration > Recipes. Essa tela só lista recipes de módulos e temas. Na pasta `Recipes/` da raiz, só as recipes de setup aparecem, na tela de setup. Para aparecer em Admin > Recipes, coloque o arquivo na pasta `Recipes/` de um módulo ou tema seu.

### B) Num site novo (setup)
Rode `src/Legos.Leads.Web` (`dotnet run --project src/Legos.Leads.Web`, http://localhost:5211). Na tela de setup, escolha **"Site novo + Captura de Leads"**. Esse projeto já referencia o módulo, então a recipe `LeadCapture` é encontrada pelo nome.
A base é a recipe `Blog`. Para usar outra, troque `"Blog"` por `"Agency"`, `"SaaS"`, `"ComingSoon"` etc. no `lead-capture.setup.recipe.json`.

## Configurar o SMTP (obrigatório para os e-mails saírem)
Admin > **Settings > Email**:
- Default provider: **SMTP**
- Aba SMTP: marque Enable, preencha **Default sender** (remetente), Host, Port, Encryption e as credenciais. Use "Send test email" para conferir.

Sem SMTP o lead é salvo e o visitante segue para "verifique seu e-mail", mas nenhum e-mail sai. O log mostra `LeadCapture: falha ao enviar...`.

## Testar de ponta a ponta
1. Abra `/inscreva-se` numa janela anônima.
2. Envie com o e-mail vazio e depois com `abc`. A página volta com "Informe seu e-mail." e depois "Informe um e-mail válido...".
3. Envie com um e-mail real. Você deve cair em `/verifique-seu-email`.
4. Admin > Conteúdo > Lead: o lead aparece com Status **Pendente**.
5. A caixa do admin recebe "Novo lead cadastrado: ...". A caixa do lead recebe "Confirme sua inscrição em ...".
6. Clique em "Confirmar minha inscrição". Você deve cair em `/conteudo-liberado`, e o Lead passa para **Confirmado**.

## Limitações e cuidados
- **A página `/conteudo-liberado` é pública.** Quem souber o endereço abre a página sem confirmar. O double opt-in valida o e-mail, mas não protege o conteúdo. Para proteger de verdade é preciso login ou um link assinado, e isso já sai do "só nativo e simples".
- **Lead duplicado:** o mesmo e-mail enviado duas vezes cria dois Leads. Bloquear isso de forma nativa exigiria uma Query (SQL ou Lucene) no workflow.
- **Anti-spam:** o formulário só tem antiforgery. Para evitar bots, ligue o **OrchardCore.ReCaptcha**, adicione o widget ReCaptcha no formulário e uma `ValidateReCaptchaTask` no workflow (a recipe ComingSoon faz assim).
- **Chaves do Data Protection:** o token do formulário (action `/workflows/invoke/...`) e os links de confirmação são criptografados com as chaves do site. Se o site for para outro servidor sem levar `App_Data` (ou sem chaves persistidas), importe a recipe de novo para gerar outro action. Os links de confirmação já enviados deixam de funcionar.
- **Link de 7 dias:** é fixo no `signalUrl` nativo. Depois disso, o lead precisa se inscrever de novo.
- **Tenants com prefixo de URL:** os redirects e o action usam `getUrlPrefix()` na hora da importação, então funcionam. Só não testei o link absoluto do e-mail (`absoluteUrl`) num tenant com prefixo.
