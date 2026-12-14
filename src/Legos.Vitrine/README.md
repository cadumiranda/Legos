# Legos.Vitrine

Bloco reutilizável de vitrine de lojas. É um módulo do Orchard Core 3.0.1 (class library, `OrchardCore.Module.Targets`). A recipe `Vitrine` fica em `Recipes/vitrine.recipe.json` e tem `issetuprecipe: false`: ela não monta um site sozinha.

O produto que usa o bloco é `src/Legos.PedeUmIfood.Web`.

## O que a recipe cria

- Tipo `Loja` (rascunho, versão, dono): título, descrição em Markdown, bairro, as taxonomias abaixo, nível, datas de início e fim do nível, nível após expirar, plano mensal, logo, fotos, ponto no mapa, horário por dia da semana e a lista `Canais` (`CanalDePedido`: tipo, URL ou número, texto do botão, ordem, ativo, principal).
- Dez taxonomias editáveis no admin, cada termo com página própria: Bairro, Categoria, Faixa de preço (escolha única), Datas festivas, Experiências, Embalagens, Eco, Dietas, Horários de refeição e Comodidades. Bairro e Categoria têm teto de destaques. Nível (Grátis, Fundadora, Destaque, Destaque com selo) não tem página pública. O peso do termo é copiado para a loja na publicação. Se o peso do nível mudar, as lojas já publicadas são atualizadas junto.
- Blog nativo (`Blog` + `BlogPost`) com as mesmas taxonomias, pilar, data de atualização, código, campanha e perguntas.
- Papéis: `Lojista` edita a própria loja e não publica. `Moderador` publica e edita qualquer loja, post, mídia e taxonomia, e vê as métricas.
- Consultas SQL e a consulta Lucene `BuscaLojas`. O índice `Lojas` é criado no fim da recipe do produto, depois das lojas, para não disputar o lock na primeira indexação. Na publicação, o nome do bairro e das outras taxonomias entra no texto do índice.
- Sitemap dos tipos públicos e dos termos semeados. Páginas de combinação ficam de fora.
- Workflows: e-mail ao placeholder `moderador@example.com` quando uma loja é criada ou atualizada (se o SMTP falhar, um `LogTask` registra o erro); timer `20 * * * *` chama a atividade `ExpirarNivelTask`; o mesmo trabalho tem o botão “Expirar níveis vencidos” em Vitrine > Métricas; cadastro de usuário atribui o papel `Lojista`, exceto quem já é `Administrator` (o usuário criado no setup).

## Código próprio

O restante é recurso nativo. O C# cobre o que a recipe não faz:

- `/ir/{loja}/{canal}` redireciona só para a URL salva no canal ativo e soma um agregado por loja, canal, dia, hora UTC, evento e origem. Não guarda IP, navegador nem cookie.
- Visita à loja (`view`) e ao post (`post_view`) entra no mesmo agregado, gravada depois da resposta para não segurar o banco durante a renderização.
- `/bairro/{bairro}/{termo}` lista a combinação só quando há pelo menos N lojas publicadas. N é a configuração do site no grupo `vitrine` (padrão 3). Abaixo disso a rota responde 404.
- O peso e a vaga de destaque são copiados do termo de nível na publicação da loja e de novo quando a taxonomia Nível é publicada.
- `/blog/rss` redireciona para o feed nativo da lista do blog (`/Contents/Lists/{id}/rss`).
- Admin em Vitrine > Métricas: visitas, cliques por canal, lojas por nível, cliques por nível e visitas de post.

A origem aceita `bairro`, `categoria`, `loja`, `busca`, `home`, `blog` e `termo`, mais `utm_source`, `utm_medium`, `utm_campaign` e `utm_content` quando o valor cabe em `^[a-zA-Z0-9_.:-]{1,40}$`.
