# Portal editorial em Orchard Core (inspirado no PublishNews)

Produto `Legos.PortalEditorial.Web`: uma recipe de setup para **Orchard Core 3.0.1** que monta um portal de notícias do mercado editorial, com a mesma estrutura do https://www.publishnews.com.br/. Ela usa **só recursos nativos**: o tema TheTheme e templates Liquid criados pela própria recipe (feature Templates). Não há tema próprio. O projeto Web só hospeda a recipe.

## Neste repositório

| Caminho | O que é |
|---|---|
| `Recipes/portal-editorial.setup.recipe.json` | A recipe de setup (`PortalEditorial`). Os templates Liquid já vão embutidos nela. |
| `templates/*.liquid` | Fonte legível dos templates. O setup executa a recipe, não estes arquivos. |
| `README.md` | Este documento. |

Para subir o site: `dotnet run --project src/Legos.PortalEditorial.Web` e, em http://localhost:5111, escolha **Portal editorial** com SQLite. Os scripts de laboratório (`ferramentas/`, `testapp/`, `screenshots-pt/`) não fazem parte desta solution.

> Não copiamos textos, logos nem imagens do PublishNews. O nome do site de teste é "Notícias do Livro". Todo o conteúdo é fictício e em português. As imagens são estantes abstratas geradas por script (`ferramentas/gerar_imagens.py`).

## Arquivos de origem (laboratório que gerou a recipe)

Estes caminhos são do material original. Nesta solution, a recipe e os `.liquid` estão nos caminhos da seção acima. Os geradores, o `testapp/` e os screenshots não foram incluídos.

| Caminho | O que é |
|---|---|
| `portal-editorial.setup.recipe.json` | **A recipe** (setup, nome `PortalEditorial`, com as imagens demo em Base64). |
| `templates/*.liquid` | Fonte dos templates Liquid. São embutidos na recipe pelo gerador. |
| `ferramentas/gerar_recipe.py` | Gera a recipe a partir dos templates e do conteúdo demo. IDs fixos: reimportar atualiza e não duplica. |
| `ferramentas/gerar_imagens.py` | Gera as imagens demo em `demo-media/`. |
| `ferramentas/capturar.py` | Tira screenshots com Playwright. |
| `screenshots-pt/` | Screenshots do site montado: home, artigo, editoria, colunas, colunista, livros, busca, empregos, newsletter, além de home e artigo no celular. |
| `testapp/` | App OC 3.0.1 de teste. `run_setup.sh` faz o setup limpo (SQLite). `smtp_sink.py` é um SMTP falso. `teste-portal-smtp.recipe.json` é só para teste. |

## 1. Análise do PublishNews

O site é feito em WordPress. Legenda: **(O)** visto no site, **(I)** inferido.

### Mapa do site e padrões de URL
| Página | URL no PublishNews | Observação |
|---|---|---|
| Home | `/` | (O) |
| Matéria | `/materias/AAAA/MM/DD/slug/` | (O) |
| Editoria (seção) | `/editorias/noticias/noticias-mercado/`, `/editorias/colunas/` | (O) hierárquica, com "Carregar mais" |
| Colunista / autor | `/colunista/slug/` | (O) foto, bio, nº de posts e lista |
| Etiqueta (tag) | `/etiquetas/slug/` (os podcasts são uma etiqueta) | (O) |
| Últimas notícias | lista cronológica | (O) |
| Empregos | `/empregos/?area=…`, `/emprego/slug/` | (O) filtros por área, "Anuncie sua vaga" (grátis, com moderação), "🔒 Ver contato" |
| Guia de fornecedores | `/fornecedores/`, `/fornecedor/slug/` | (O) categorias e cadastro |
| Vídeos | `/videos/`, `/video/slug/` | (O) |
| Mais vendidos | `/livros/` | (I) bloqueado pelo Cloudflare. Pelas matérias, é uma lista semanal com categorias (Geral, Ficção, Não ficção…), posição, variação, autor, editora e exemplares |
| Prêmios | `/premios/` | (O) página estática com tabelas |
| Newsletter | `/newsletter/` | (O) nome, e-mail, newsletter diária e temas, honeypot anti-spam |
| Anuncie | `/anuncie/` | (O) página comercial com contato |
| Minha conta | `/assinatura/minha-conta/` | (O) login: Meus dados, Favoritos, Newsletters, Excluir conta |
| Busca | `/?s=termo` | (O) com contagem de resultados |
| Institucionais | `/politica-de-privacidade/`, `/politica-de-ia/` | (O) |
| Agenda / eventos | Não há página própria, só a editoria "Eventos Literários" | (I) |

### Estrutura da home (O)
- **Topo**
  - Faixa de publicidade e banner topo, com o rótulo "Publicidade".
  - Cabeçalho azul-claro: botão Menu (gaveta lateral com todas as editorias), logo, botão "Newsletter (Grátis)", ícone da conta e busca.
  - Menu principal: Últimas notícias, Empregos, Colunas, Podcasts, Vídeos, Mais vendidos, Anuncie.
- **Coluna principal**
  1. Destaque: 1 matéria grande e 3 laterais.
  2. Últimas Notícias: 6 cards com etiqueta amarela, título, resumo, autor e data.
  3. Opinião.
  4. Colunistas.
  5. Podcast.
  6. Vídeos.
  7. "O Mercado em Números": 4 indicadores.
  8. "Veja também".
- **Lateral:** publicidade, caixa Newsletter Diária, Mais Lidas (numeradas de 1 a 5), publicidade, Balcão de Empregos (5 vagas), Guia de Fornecedores (5).
- **Rodapé:** caixa de newsletter ("toda segunda e quinta"), colunas Institucional, Legal e Serviços, e redes sociais.

### Página da matéria (O)
- Topo: Voltar, etiqueta da editoria, título, autor com avatar, data e "X min de leitura".
- Corpo: imagem com legenda, linha fina, texto, Tags e Compartilhar.
- Depois do texto: caixa do autor ("Ver todos os artigos"), Leia também (3) e "Gostou deste conteúdo?" (newsletter).
- Lateral: Mais Lidas e publicidade.

### Tipos de conteúdo identificados
- Matéria
- Autor/Colunista
- Editoria (taxonomia hierárquica)
- Etiqueta
- Vaga
- Fornecedor
- Vídeo
- Lista de mais vendidos
- Página institucional
- Banner
- Assinante de newsletter
- Usuário/conta

Não vimos comentários.

## 2. Mapeamento PublishNews → Orchard Core (nativo)

| PublishNews | Orchard Core nesta recipe |
|---|---|
| Matéria | Tipo **Materia**: Title, HtmlBody (editor visual), PublishLater (agendar), SEO. Campos LinhaFina, Imagem (Media), Legenda, **Editoria** (Taxonomy, obrigatória), **Tags** (Taxonomy com editor de tags), **Autor** (ContentPicker). |
| URL `/materias/AAAA/MM/DD/slug` | Padrão do **Autoroute** `materias/{{ ContentItem.CreatedUtc \| date: '%Y/%m/%d' }}/{{ ContentItem \| display_text \| slugify }}`. Testado: uma matéria sem caminho gerou `materias/2026/11/24/materia-publicada-sem-caminho-fixo`. |
| Editorias hierárquicas | Taxonomia **Editorias**: Notícias, com 10 filhas (Atualidades, Mercado Editorial, Opinião…), e Colunas. Os termos têm URL própria (`/editorias/noticias/mercado-editorial`), e o template `TermoListagem` lista as matérias com paginação `?pagina=`. Notícias lista tudo, menos Colunas. Colunas mostra a grade de colunistas. |
| Etiquetas / Podcasts | Taxonomia **Etiquetas**, em `/etiquetas/podcast`. |
| Colunista | Tipo **Autor**: Foto, Bio, Colunista (sim/não), NomeColuna, URL `/colunista/slug`. A página traz a contagem e a lista via a query SQL `MateriasPorAutor`. |
| Últimas notícias | Container **ListaMaterias** (ListPart), em `/ultimas-noticias` com paginação. |
| Home em blocos | Página **Pagina** (`inicio`, HomeRoute) com FlowPart e widgets **BlocoLiquid**: Últimas, Opinião, Colunistas, Podcast, Vídeos, Mercado em Números, Banner. A zona **Destaque** (camada Homepage) recebe destaque + 3 laterais. A zona **Final** recebe "Veja também". |
| Escolha editorial do destaque / Mais Lidas | Item **Curadoria** (alias `curadoria-home`) com ContentPickers: Principal, Laterais, MaisLidas. O editor escolhe as matérias no painel. |
| Lateral fixa | Camada **Always**, zona Sidebar: banner, Newsletter, Mais Lidas, Mais vendidos (top 5), Balcão de Empregos, Guia de Fornecedores. |
| Menus (principal, gaveta, rodapé) | 5 menus nativos, `main-menu`, `menu-editorias`, `menu-institucional`, `menu-legal` e `menu-servicos`, lidos pelo `Layout.liquid`. |
| Layout / visual | Template **Layout** (Liquid) sobre o TheTheme, com Bootstrap 5. O CSS fica no template `EstiloPortal`. Fontes Source Serif 4 e Inter. Cada tipo tem templates de exibição (Summary, Destaque, Lateral, Linha). |
| Publicidade | Tipo **Banner**: Posição (topo/lateral/meio/rodapé), Imagem, Link, PublishLater/ArchiveLater para programar a veiculação. Query `BannersPorPosicao`. Sem imagem, aparece a caixa "Publicidade". |
| Empregos | Tipo **Vaga** (Empresa, Área, Local, Modelo, Salário, Sobre, Requisitos, Contato, ArchiveLater) e taxonomia **Áreas**, com filtros em `/empregos/area/…`. O formulário público em `/empregos/anunciar` passa por um workflow que cria a vaga **em rascunho** (moderação) e avisa a redação por e-mail. |
| Fornecedores | Tipo **Fornecedor** e taxonomia **Categorias** (`/fornecedores/categoria/…`), com cadastro público moderado (`/fornecedores/cadastrar`). |
| Vídeos | Tipo **Video**: YoutubeField, Capa, Descrição. |
| Mais vendidos | Tipo **ListaMaisVendidos** (Período, Nota) com BagPart de **PosicaoRanking** (Categoria, Posição, Posição anterior, Autor, Editora, Exemplares). A página `/livros` mostra a lista atual em abas por categoria, com ▲▼/NOVO, e as listas anteriores. |
| Mercado em Números | Tipo **Indicador**: Número, Descrição, Link. |
| Agenda | Tipo **Evento** (Início, Fim, Local, Link, Imagem) e query `EventosProximos`, em `/agenda`. É um extra que o PublishNews não tem como página. |
| Newsletter | **Forms** + **Workflows**, com double opt-in: o formulário cria um **Assinante** (Pendente) e manda o e-mail de confirmação. O link de confirmação muda o status para Confirmado e leva a `/newsletter/confirmada`. Há 3 formulários (página, lateral e rodapé) com interesses. A redação recebe aviso. |
| Anuncie | Página com formulário que cria **MensagemContato** e envia e-mail à redação. |
| Busca | **Lucene**, índice `Portal`, em `/search?Terms=…` (anônimo pode buscar). |
| Prêmios, políticas | Páginas **Pagina** com HTML. |
| Datas em português | LocalizationSettings `pt-BR` ("21 de novembro de 2026"). |
| Sitemap | **Sitemaps**: `/sitemap.xml` com 59 URLs. |
| Login / Minha conta | Login nativo (**Users**). Só isso. Veja as lacunas abaixo. |
| Papéis | Editor, Author e Contributor, com permissões configuradas. |

## 3. Como importar e testar

**Opção A: site novo.**
1. A recipe já está em `Recipes/` deste projeto (`OrchardCore.Application.Cms.Targets`).
2. Rode `dotnet run --project src/Legos.PortalEditorial.Web`.
3. Na tela de setup (http://localhost:5111), escolha **"Portal editorial"**.

**Opção B: AutoSetup.** O laboratório original usava `testapp/run_setup.sh` com `RecipeName=PortalEditorial` e SQLite. Esse script não está nesta solution. O caminho daqui é a opção A: a senha de admin é criada na tela de setup e não fica no repositório.

Para regerar a recipe depois de editar um template, o laboratório usava `python3 ferramentas/gerar_recipe.py`. Esse gerador também não está nesta solution; a recipe em `Recipes/` é a que o setup executa.

**Depois de instalar, troque:**
- **E-mail da redação:** `redacao@exemplo.com.br`, nos workflows (Workflows > editar a tarefa de e-mail). Ou edite `EMAIL_REDACAO` no gerador e regere a recipe.
- **SMTP:** Configurações > E-mail. Sem SMTP, os formulários continuam funcionando: o item é criado, e a falha de e-mail vai para o log.
- **Conteúdo demo:**
  - nome do site e textos
  - imagens e links dos banners
  - links do YouTube nos vídeos
  - indicadores, marcados como fictícios
  - lista de mais vendidos
  - redes sociais no `Layout`

## 4. O que foi verificado

- **Setup:** a recipe roda num SQLite novo **sem nenhuma linha de erro** no log. Testei várias vezes, e reimportar não duplica nada.
- **Páginas:** as 35 URLs testadas responderam **200** e mostram os blocos esperados:
  - **Home:** destaque + 3, Últimas (6), Opinião, Colunistas (3), Podcast, Vídeos (3), Mercado em Números (4), Veja também. Na lateral: newsletter, Mais Lidas (5), Mais vendidos (5), Empregos (5), Fornecedores (5).
  - **Listagens:**
    - editorias: pai, filha e Colunas; `?pagina=2` funciona
    - etiqueta, colunista e últimas (com página 2)
  - **Matéria:** Leia também mostra 3. Se a editoria tiver poucas matérias, completa com as mais recentes.
  - **Busca:** `editora` → 3 resultados.
  - **Mais vendidos:** `/livros`, lista e abas.
  - **Empregos e fornecedores:** listas, filtros por área e categoria, página da vaga e do fornecedor.
  - **Outras:** vídeos, agenda, evento, newsletter, anuncie, prêmios, políticas, `sitemap.xml`.
- **Formulários com o SMTP falso:**
  - **Newsletter:** a inscrição redireciona para "verifique seu e-mail". Chegaram 2 e-mails, um ao assinante e outro à redação. O link de confirmação muda o Assinante para **Confirmado** e leva a `/newsletter/confirmada`. Aspas e `<b>` no nome ficam guardados como texto.
  - **Erros:** um e-mail inválido volta para o formulário. Na vaga sem título, as mensagens de erro aparecem nos campos.
  - **Vaga, fornecedor e anuncie:** criam itens **em rascunho** e enviam e-mail à redação. A vaga em rascunho dá 404 no site até ser publicada.
- **Screenshots:** em `screenshots-pt/`, desktop 1366 px e celular 390 px. O layout segue o do PublishNews: cabeçalho azul, títulos com serifa, etiquetas amarelas, cards com borda e caixas amarelas na lateral.

**Não verificado:**
- envio por um SMTP real
- performance com volume real de conteúdo
- navegação no painel admin, só o básico
- acessibilidade
- outros navegadores além do Chrome

Uma observação: na recipe de teste (que chama a principal como passo aninhado e importa mais conteúdo), o Lucene uma vez deu erro de lock do índice durante o setup. Isso não aconteceu com a recipe principal. Se ocorrer, basta reconstruir o índice em Busca > Índices.

## 5. O que não está coberto, ou precisaria de código próprio

| Recurso do PublishNews | Situação |
|---|---|
| **Mais Lidas automático** (por visualizações) | O OC não conta visualizações. Aqui é curadoria manual. Automatizar exige um módulo que conte acessos, ou um import vindo do Google Analytics. |
| **Minha conta** (favoritos, preferências de newsletter, excluir conta), **assinatura/paywall** | Só há login e cadastro nativos. Favoritos, preferências e paywall precisam de módulo próprio, ou de uma integração de pagamento. |
| **Envio da newsletter** (diária, listas, descadastro em massa) | O OC guarda os assinantes, mas não dispara campanhas. Use um serviço de e-mail (Mailchimp, Brevo…) via export ou integração. |
| **Servidor de anúncios** (rodízio, contagem de impressões e cliques, cortina) | Os banners são programados por data, sem contagem. Para métricas, use um ad server (Google Ad Manager) num BlocoHtml, ou um módulo. |
| **Import da lista de mais vendidos** de planilha | Hoje é cadastro manual no BagPart. Um import CSV pede código, ou a API do OC. |
| **Honeypot** anti-spam | Não é nativo. Alternativa nativa: o **reCAPTCHA** (feature OrchardCore.ReCaptcha) nos formulários. |
| **"🔒 Ver contato"** da vaga | O contato aparece direto. Esconder dos robôs pede JavaScript ou login (camada/regra por usuário logado é nativa e pode ser usada). |
| **Busca sem acento** ("revisao" acha "Revisão") e **texto "N resultados"** | O analisador padrão do Lucene não remove acentos. Analisador em português se configura no `appsettings.json` (sem recipe), e o layout da página de busca é o padrão do OC. |
| **Selo "Nova"** dinâmico nas vagas e **"Carregar mais"** infinito | No lugar do "Carregar mais", usamos links de página. O selo pode ser feito em Liquid comparando datas, mas não foi feito. |
| **Tempo de leitura** | É uma estimativa simples em Liquid (palavras ÷ 200). |
| **Tema próprio** | Não foi necessário: tudo coube em Liquid sobre o TheTheme. Vale um tema próprio (projeto .NET) se quiserem empacotar e minificar o CSS, versionar o visual em git ou usar Razor. |
