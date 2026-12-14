# Pede Um Ifood

Produto de exemplo da vitrine. A recipe de setup `PedeUmIfood` fica em `Recipes/pedeumifood.setup.recipe.json`. Ela roda a recipe `Vitrine` e acrescenta tema, menu, páginas, bairros do Rio, categorias, seis lojas fictícias e dois posts marcados como exemplo.

```bash
dotnet run --project src/Legos.PedeUmIfood.Web
```

Abra http://localhost:5311. Na tela de setup escolha **Pede Um Ifood**, fuso `America/Sao_Paulo` e banco **SQLite** (a connection string fica vazia). Crie o usuário admin na tela. A senha não fica no repositório. `App_Data/` também não entra no git.

Placeholders, de propósito: `admin@example.com`, `moderador@example.com` e links `https://example.com/pedido/...`. Telefones de exemplo viram `https://wa.me/55...` ou `tel:+55...`. Não há SMTP configurado: o workflow de e-mail cai no log e o site continua no ar.

As fotos em `wwwroot/vitrine/` são ilustrações geradas para este demo (hero, azulejos de categoria e fotos das lojas exemplo). Não são fotos de estabelecimentos reais. As mesmas fotos das lojas também entram na recipe como mídia, para o campo de foto funcionar.

## O que dá para ver

- Início, com o botão “Usar minha localização”. A coordenada é calculada no navegador, comparada com o centro dos bairros e não é enviada ao servidor. O navegador guarda só o slug do bairro, em `localStorage` (`vitrine-bairro`). A página `/privacidade` descreve isso.
- `/loja/forno-do-largo`, `/bairro/copacabana`, `/categoria/pizza`, `/busca` (filtros das dez taxonomias, recolhidos no celular) e `/bairro/copacabana/pizza`.
- `/bairro/tijuca/pizza` responde 404: a combinação fica abaixo do mínimo de 3 lojas. O mínimo se edita em Configurações > vitrine.
- A busca segue o peso do nível (selo, destaque, fundadora, grátis). “Aberto agora” compara o horário do dia com a hora local do site.
- Blog em `/blog`, com RSS em `/blog/rss`. O bloco de lojas do post respeita as taxonomias preenchidas no post (bairro, categoria e as outras), só inclui quem autorizou citação e segue o peso do nível. Açaí do Quiosque não entra porque a autorização está desligada.
- O botão de pedido passa por `/ir/...` e volta para o link salvo no canal. Destino desconhecido, canal inativo ou URL vazia respondem 404.
- Em Copacabana o teto de destaque é 1. A loja com selo fica na vaga; a Fundadora vem em seguida; o outro destaque passa para o fim da faixa.

Eco, embalagem e dieta aparecem como “informado pela loja”: o site não emite selo. O JSON-LD de horário inclui cada intervalo `abre-fecha` de cada dia. O café de exemplo usa dois intervalos no mesmo dia (`07:00-11:00, 14:00-18:00`).

A Fatia da Esquina tem o fim do nível em 2026-12-01, então já venceu. O timer `20 * * * *` (e o botão em Admin > Vitrine > Métricas) troca o nível dela para Grátis. Antes disso a página ainda mostra Destaque. O índice de busca é preenchido na publicação das lojas; a recipe não dispara um rebuild que disputa o lock do Lucene.
