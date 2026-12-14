#!/usr/bin/env python3
import base64, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"
MEDIA = ROOT / "wwwroot" / "vitrine"
VITRINE_OUT = ROOT.parent / "Legos.Vitrine" / "Recipes" / "vitrine.recipe.json"
PRODUCT_OUT = ROOT / "Recipes" / "pedeumifood.setup.recipe.json"

def cid(prefix):
    value = (prefix + "0" * 26)[:26]
    assert len(value) == 26, prefix
    return value

assert cid("vtnivelgratis") == "vtnivelgratis0000000000000"
TAX_BAIRRO, TAX_CATEGORIA = cid("vttxbairro"), cid("vttxcategoria")
TAX_PRECO, TAX_OCASIAO = cid("vttxpreco"), cid("vttxocasiao")
TAX_EXPERIENCIA, TAX_EMBALAGEM = cid("vttxexperi"), cid("vttxembala")
TAX_ECO, TAX_DIETA = cid("vttxeco"), cid("vttxdieta")
TAX_HORARIO, TAX_COMODIDADE, TAX_NIVEL = cid("vttxhorario"), cid("vttxcomodi"), cid("vttxnivel")
NIVEL = {"gratis": cid("vtnivelgratis"), "funda": cid("vtnivelfunda"), "desta": cid("vtniveldesta"), "selo": cid("vtnivelselo")}
HOME, BUSCA, SOBRE, PRIV, BLOG = cid("vthome"), cid("vtbusca"), cid("vtsobre"), cid("vtprivacidade"), cid("vtblog")
MENU, FOOTER = cid("vtmenu"), cid("vtfooteraviso")
IDS = {
    "HOME": HOME, "BUSCA": BUSCA, "SOBRE": SOBRE, "PRIV": PRIV, "BLOG": BLOG,
    "TAX_BAIRRO": TAX_BAIRRO, "TAX_CATEGORIA": TAX_CATEGORIA, "TAX_PRECO": TAX_PRECO,
    "TAX_OCASIAO": TAX_OCASIAO, "TAX_EXPERIENCIA": TAX_EXPERIENCIA, "TAX_EMBALAGEM": TAX_EMBALAGEM,
    "TAX_ECO": TAX_ECO, "TAX_DIETA": TAX_DIETA, "TAX_HORARIO": TAX_HORARIO, "TAX_COMODIDADE": TAX_COMODIDADE,
    "TAX_NIVEL": TAX_NIVEL, "NIVEL_SELO": NIVEL["selo"], "NIVEL_FUNDA": NIVEL["funda"],
    "NIVEL_DESTA": NIVEL["desta"], "NIVEL_GRATIS": NIVEL["gratis"],
}

def part(name, position, extra=None, display=None):
    settings = {"ContentTypePartSettings": {"Position": str(position)}}
    if display:
        settings["ContentTypePartSettings"]["DisplayName"] = display
    if extra:
        settings.update(extra)
    return {"PartName": name, "Name": name, "Settings": settings}

def autoroute(position, pattern, homepage=False, contained=False):
    settings = {"AllowCustomPath": True, "Pattern": pattern, "ShowHomepageOption": homepage}
    if contained:
        settings["ManageContainedItemRoutes"] = True
    return part("AutoroutePart", position, {"AutoroutePartSettings": settings})

def field(kind, name, display, position, extra=None):
    settings = {"ContentPartFieldSettings": {"DisplayName": display, "Position": str(position)}}
    if extra:
        settings.update(extra)
    return {"FieldName": kind, "Name": name, "Settings": settings}

def text(name, display, position, **extra):
    body = {"ContentPartFieldSettings": {"DisplayName": display, "Position": str(position)}}
    if extra.get("area"):
        body["ContentPartFieldSettings"]["Editor"] = "TextArea"
    if extra.get("hint") or extra.get("required"):
        body["TextFieldSettings"] = {"Hint": extra.get("hint", ""), "Required": extra.get("required", False)}
    if "options" in extra:
        body["ContentPartFieldSettings"]["Editor"] = "PredefinedList"
        body["TextFieldPredefinedListEditorSettings"] = {
            "Options": [{"name": item, "value": item} for item in extra["options"]],
            "Editor": 1, "DefaultValue": extra.get("default", extra["options"][0]),
        }
    return {"FieldName": "TextField", "Name": name, "Settings": body}

def tax(name, display, position, taxonomy_id, unique=False):
    return field("TaxonomyField", name, display, position, {"TaxonomyFieldSettings": {
        "TaxonomyContentItemId": taxonomy_id, "Unique": unique, "LeavesOnly": False, "Required": False}})

def ctype(name, display, parts, **flags):
    settings = {"Creatable": flags.get("creatable", True), "Listable": flags.get("listable", True),
                "Draftable": flags.get("draftable", True), "Versionable": flags.get("versionable", True),
                "Securable": flags.get("securable", False)}
    body = {"ContentTypeSettings": settings}
    if flags.get("fulltext"):
        body["FullTextAspectSettings"] = {"IncludeFullTextTemplate": True, "IncludeBodyAspect": True, "IncludeDisplayText": True,
            "FullTextTemplate": "{{ ContentItem.DisplayText }} {{ ContentItem.Content.MarkdownBodyPart.Markdown }} {{ ContentItem.Content.Loja.Endereco.Text }} {{ ContentItem.Content.Loja.TextoBusca.Text }}"}
    return {"Name": name, "DisplayName": display, "Settings": body, "ContentTypePartDefinitionRecords": parts}

def content_model():
    loja_fields = [
        text("Endereco", "Endereço", 0, hint="Opcional."),
        tax("Bairro", "Bairro", 1, TAX_BAIRRO, True), tax("Categorias", "Categorias", 2, TAX_CATEGORIA),
        tax("FaixaPreco", "Faixa de preço", 3, TAX_PRECO, True), tax("DatasFestivas", "Datas festivas e ocasiões", 4, TAX_OCASIAO),
        tax("Experiencias", "Experiências", 5, TAX_EXPERIENCIA), tax("Embalagens", "Embalagens", 6, TAX_EMBALAGEM),
        tax("Eco", "Eco friendly e sustentabilidade", 7, TAX_ECO), tax("Dietas", "Dietas e restrições", 8, TAX_DIETA),
        tax("Horarios", "Horários de refeição", 9, TAX_HORARIO), tax("Comodidades", "Comodidades", 10, TAX_COMODIDADE),
        tax("Nivel", "Nível", 11, TAX_NIVEL, True), tax("NivelAposExpirar", "Nível após expirar", 12, TAX_NIVEL, True),
        field("DateField", "InicioNivel", "Início do nível", 13), field("DateField", "FimNivel", "Fim do nível", 14),
        field("BooleanField", "PlanoMensal", "Plano mensal", 15), field("DateField", "InicioPlano", "Início do plano", 16),
        field("MediaField", "Logo", "Logo", 17, {"MediaFieldSettings": {"Multiple": False}}),
        field("MediaField", "Fotos", "Fotos", 18, {"MediaFieldSettings": {"Multiple": True}}),
        field("GeoPointField", "Ponto", "Ponto no mapa", 19),
        field("BooleanField", "AutorizaCitacao", "Autoriza citação em post", 20),
        field("NumericField", "PesoNivel", "Peso do nível (automático)", 21),
        field("BooleanField", "EmDestaque", "Ocupa vaga de destaque (automático)", 22),
        text("TextoBusca", "Texto de busca (automático)", 23, hint="Preenchido na publicação com bairro, categorias e demais taxonomias."),
    ]
    horas = [text(day, label, i, hint="Ex.: 11:00-23:00. Vazio se fechado.") for i, (day, label) in enumerate([
        ("Segunda", "Segunda"), ("Terca", "Terça"), ("Quarta", "Quarta"), ("Quinta", "Quinta"),
        ("Sexta", "Sexta"), ("Sabado", "Sábado"), ("Domingo", "Domingo")])]
    canal = [text("Tipo", "Tipo", 0, hint="site, whatsapp, telefone, ifood, 99food, keeta ou outro."),
             text("Url", "URL ou número", 1), text("TextoBotao", "Texto do botão", 2),
             field("NumericField", "Ordem", "Ordem", 3), field("BooleanField", "Ativo", "Ativo", 4),
             field("BooleanField", "Principal", "Principal", 5)]
    post_fields = [
        tax("Bairro", "Bairro", 0, TAX_BAIRRO, True), tax("Categorias", "Categorias", 1, TAX_CATEGORIA),
        tax("FaixaPreco", "Faixa de preço", 2, TAX_PRECO, True), tax("DatasFestivas", "Datas festivas", 3, TAX_OCASIAO),
        tax("Experiencias", "Experiências", 4, TAX_EXPERIENCIA), tax("Embalagens", "Embalagens", 5, TAX_EMBALAGEM),
        tax("Eco", "Eco friendly", 6, TAX_ECO), tax("Dietas", "Dietas", 7, TAX_DIETA),
        tax("Horarios", "Horários", 8, TAX_HORARIO), tax("Comodidades", "Comodidades", 9, TAX_COMODIDADE),
        text("Pilar", "Pilar", 10, options=["Onde comer", "Guia", "Lojas da vitrine", "Datas e ocasiões"]),
        field("DateField", "DataAtualizacao", "Data de atualização", 11),
        text("Codigo", "Código do post", 12, hint="Ex.: p01"), text("Campanha", "Campanha UTM", 13, hint="Padrão blog_m1"),
        field("ContentPickerField", "Menciona", "Lojas citadas", 14, {"ContentPickerFieldSettings": {"Multiple": True, "DisplayedContentTypes": ["Loja"]}}),
    ]
    simples = [text("Descricao", "Descrição", 0, area=True)]
    def term(name, display, pattern):
        return ctype(name, display, [part("TitlePart", 0), autoroute(1, pattern, contained=True), part(name, 2)], creatable=False, listable=False)
    types = [
        ctype("Loja", "Loja", [part("TitlePart", 0), autoroute(1, "loja/{{ ContentItem | display_text | slugify }}"),
            part("MarkdownBodyPart", 2), part("SeoMetaPart", 3), part("Loja", 4), part("Horario", 5, display="Horário"),
            {"PartName": "BagPart", "Name": "Canais", "Settings": {"ContentTypePartSettings": {"Position": "6", "DisplayName": "Canais de pedido"}, "BagPartSettings": {"ContainedContentTypes": ["CanalDePedido"]}}}], securable=True, fulltext=True),
        ctype("CanalDePedido", "Canal de pedido", [part("CanalDePedido", 0)], creatable=False, listable=False, draftable=False, versionable=False),
        ctype("Pergunta", "Pergunta", [part("Pergunta", 0)], creatable=False, listable=False, draftable=False, versionable=False),
        ctype("Pagina", "Página", [part("TitlePart", 0), autoroute(1, "{{ ContentItem | display_text | slugify }}", True), part("HtmlBodyPart", 2), part("SeoMetaPart", 3)], securable=True),
        ctype("Blog", "Blog", [part("TitlePart", 0), autoroute(1, "{{ ContentItem | display_text | slugify }}"),
            part("ListPart", 2, {"ListPartSettings": {"PageSize": 10, "ContainedContentTypes": ["BlogPost"]}}), part("SeoMetaPart", 3)], securable=True),
        ctype("BlogPost", "Post do blog", [part("TitlePart", 0), autoroute(1, "blog/{{ ContentItem | display_text | slugify }}"),
            part("MarkdownBodyPart", 2), part("BlogPost", 3),
            {"PartName": "BagPart", "Name": "Perguntas", "Settings": {"ContentTypePartSettings": {"Position": "4", "DisplayName": "Perguntas"}, "BagPartSettings": {"ContainedContentTypes": ["Pergunta"]}}},
            part("SeoMetaPart", 5)], securable=True),
        term("Bairro", "Bairro", "bairro/{{ ContentItem | display_text | slugify }}"),
        term("Categoria", "Categoria", "categoria/{{ ContentItem | display_text | slugify }}"),
        term("FaixaPreco", "Faixa de preço", "preco/{{ ContentItem | display_text | slugify }}"),
        term("DataFestiva", "Data festiva", "ocasiao/{{ ContentItem | display_text | slugify }}"),
        term("Experiencia", "Experiência", "experiencia/{{ ContentItem | display_text | slugify }}"),
        term("Embalagem", "Embalagem", "embalagem/{{ ContentItem | display_text | slugify }}"),
        term("Eco", "Eco friendly", "eco/{{ ContentItem | display_text | slugify }}"),
        term("Dieta", "Dieta", "dieta/{{ ContentItem | display_text | slugify }}"),
        term("HorarioRefeicao", "Horário de refeição", "horario/{{ ContentItem | display_text | slugify }}"),
        term("Comodidade", "Comodidade", "comodidade/{{ ContentItem | display_text | slugify }}"),
        ctype("Nivel", "Nível", [part("TitlePart", 0), part("Nivel", 1)], creatable=False, listable=False),
    ]
    parts = [
        {"Name": "Loja", "ContentPartFieldDefinitionRecords": loja_fields},
        {"Name": "Horario", "ContentPartFieldDefinitionRecords": horas},
        {"Name": "CanalDePedido", "ContentPartFieldDefinitionRecords": canal},
        {"Name": "BlogPost", "ContentPartFieldDefinitionRecords": post_fields},
        {"Name": "Pergunta", "ContentPartFieldDefinitionRecords": [text("Pergunta", "Pergunta", 0), text("Resposta", "Resposta", 1, area=True)]},
        {"Name": "Nivel", "ContentPartFieldDefinitionRecords": [field("NumericField", "Peso", "Peso na listagem", 0), field("BooleanField", "VagaDestaque", "Ocupa vaga de destaque", 1)]},
        {"Name": "Bairro", "ContentPartFieldDefinitionRecords": [text("Descricao", "Descrição", 0, area=True), field("NumericField", "TetoDestaque", "Teto de destaques", 1), field("GeoPointField", "Ponto", "Centro do bairro", 2)]},
        {"Name": "Categoria", "ContentPartFieldDefinitionRecords": [text("Descricao", "Descrição", 0, area=True), field("NumericField", "TetoDestaque", "Teto de destaques", 1)]},
    ] + [{"Name": name, "ContentPartFieldDefinitionRecords": simples} for name in ["FaixaPreco", "DataFestiva", "Experiencia", "Embalagem", "Eco", "Dieta", "HorarioRefeicao", "Comodidade"]]
    return types, parts

def own():
    return {"Owner": "[js: parameters('AdminUserId')]", "Author": "[js: parameters('AdminUsername')]", "Latest": True, "Published": True}

def termo(item_id, kind, title, path, taxonomy_id, extra=None):
    item = {"ContentItemId": item_id, "ContentType": kind, "DisplayText": title, "TitlePart": {"Title": title},
            "AutoroutePart": {"Path": path, "Absolute": True}, "TermPart": {"TaxonomyContentItemId": taxonomy_id}}
    if extra:
        item[kind] = extra
    return item

def taxonomy(item_id, title, alias, kind, terms, path):
    return {"ContentItemId": item_id, "ContentType": "Taxonomy", "DisplayText": title, **own(), "TitlePart": {"Title": title},
            "AliasPart": {"Alias": alias}, "AutoroutePart": {"Path": path, "RouteContainedItems": True, "Absolute": True},
            "TaxonomyPart": {"TermContentType": kind, "Terms": terms}}

def seeded_terms():
    catalog = {}
    bairros = [("copacabana", "Copacabana", -22.9711, -43.1868, 1), ("ipanema", "Ipanema", -22.9838, -43.2048, 3),
               ("leblon", "Leblon", -22.9844, -43.2236, 3), ("botafogo", "Botafogo", -22.9511, -43.1842, 3),
               ("flamengo", "Flamengo", -22.9296, -43.1762, 3), ("tijuca", "Tijuca", -22.9253, -43.2362, 3),
               ("centro", "Centro", -22.9035, -43.1765, 3), ("lapa", "Lapa", -22.9133, -43.1800, 3),
               ("barra", "Barra da Tijuca", -23.0004, -43.3654, 3), ("meier", "Méier", -22.9022, -43.2781, 3)]
    catalog["bairro"] = {}
    bairro_terms = []
    for slug, title, lat, lng, teto in bairros:
        item_id = cid("vtb" + slug[:8]); catalog["bairro"][slug] = item_id
        bairro_terms.append(termo(item_id, "Bairro", title, f"bairro/{slug}", TAX_BAIRRO, {"Descricao": {"Text": f"Lojas que informaram {title}."}, "TetoDestaque": {"Value": teto}, "Ponto": {"Latitude": lat, "Longitude": lng}}))
    categorias = [("pizza", "Pizza", 3), ("japones", "Japonês", 3), ("hamburguer", "Hambúrguer", 3), ("marmita", "Marmita", 3),
                  ("acai-e-doces", "Açaí e doces", 3), ("padaria", "Padaria", 3), ("arabe", "Árabe", 3), ("brasileira", "Brasileira", 3),
                  ("saudavel", "Saudável", 3), ("lanches", "Lanches", 3), ("cafeteria", "Cafeteria", 3)]
    catalog["categoria"] = {}
    categoria_terms = []
    for slug, title, teto in categorias:
        item_id = cid("vtc" + slug[:8]); catalog["categoria"][slug] = item_id
        categoria_terms.append(termo(item_id, "Categoria", title, f"categoria/{slug}", TAX_CATEGORIA, {"Descricao": {"Text": title}, "TetoDestaque": {"Value": teto}}))
    groups = {
        "preco": ("FaixaPreco", "preco", TAX_PRECO, [("ate-30", "R$ (até R$30 por pessoa)"), ("30-a-60", "R$$ (R$30–R$60)"), ("acima-de-60", "R$$$ (acima de R$60)")]),
        "ocasiao": ("DataFestiva", "ocasiao", TAX_OCASIAO, [("natal", "Natal"), ("ano-novo", "Ano-Novo"), ("carnaval", "Carnaval"), ("pascoa", "Páscoa"), ("dia-das-maes", "Dia das Mães"), ("dia-dos-namorados", "Dia dos Namorados"), ("festa-junina", "Festa Junina"), ("dia-de-jogo", "Dia de jogo"), ("aniversario", "Aniversário")]),
        "experiencia": ("Experiencia", "experiencia", TAX_EXPERIENCIA, [("a-dois", "A dois"), ("familia", "Família"), ("kids", "Kids"), ("happy-hour", "Happy hour"), ("almoco-de-trabalho", "Almoço de trabalho"), ("maratona", "Maratona de série"), ("de-madrugada", "Madrugada")]),
        "embalagem": ("Embalagem", "embalagem", TAX_EMBALAGEM, [("para-presente", "Para presente"), ("retornavel", "Retornável"), ("compostavel", "Compostável/biodegradável"), ("sem-plastico", "Sem plástico"), ("kit-festa", "Kit para festa")]),
        "eco": ("Eco", "eco", TAX_ECO, [("locais", "Ingredientes locais"), ("organicos", "Orgânicos"), ("reduz-desperdicio", "Reduz desperdício"), ("entrega-de-bike", "Entrega de bike")]),
        "dieta": ("Dieta", "dieta", TAX_DIETA, [("vegano", "Vegano"), ("vegetariano", "Vegetariano"), ("sem-gluten", "Sem glúten"), ("sem-lactose", "Sem lactose"), ("low-carb", "Low carb"), ("halal-kosher", "Halal/kosher")]),
        "horario": ("HorarioRefeicao", "horario", TAX_HORARIO, [("cafe", "Café da manhã"), ("almoco", "Almoço"), ("tarde", "Tarde"), ("jantar", "Jantar"), ("madrugada", "Madrugada")]),
        "comodidade": ("Comodidade", "comodidade", TAX_COMODIDADE, [("retirada", "Retirada no local"), ("agendamento", "Agendamento de pedido"), ("empresas", "Pedido para empresas"), ("encomenda", "Encomenda")]),
    }
    documents = [taxonomy(TAX_BAIRRO, "Bairros", "bairros", "Bairro", bairro_terms, "bairros"), taxonomy(TAX_CATEGORIA, "Categorias", "categorias", "Categoria", categoria_terms, "categorias")]
    for key, (kind, prefix, tax_id, rows) in groups.items():
        catalog[key] = {}
        terms = []
        for slug, title in rows:
            item_id = cid("vt" + key[:4] + slug)
            catalog[key][slug] = item_id
            terms.append(termo(item_id, kind, title, f"{prefix}/{slug}", tax_id, {"Descricao": {"Text": title}}))
        documents.append(taxonomy(tax_id, kind, key, kind, terms, prefix + "s"))
    nivel_terms = []
    for key, title, peso, vaga in [("gratis", "Grátis", 10, False), ("funda", "Fundadora", 20, False), ("desta", "Destaque", 30, True), ("selo", "Destaque com selo", 40, True)]:
        nivel_terms.append({"ContentItemId": NIVEL[key], "ContentType": "Nivel", "DisplayText": title, "TitlePart": {"Title": title}, "TermPart": {"TaxonomyContentItemId": TAX_NIVEL}, "Nivel": {"Peso": {"Value": peso}, "VagaDestaque": {"Value": vaga}}})
    documents.append(taxonomy(TAX_NIVEL, "Nível", "nivel", "Nivel", nivel_terms, "niveis"))
    return documents, catalog

def horas(texto):
    return {day: {"Text": texto} for day in ["Segunda", "Terca", "Quarta", "Quinta", "Sexta", "Sabado", "Domingo"]}

def canal(item_id, tipo, url, ordem, principal, texto, ativo=True):
    return {"ContentItemId": item_id, "ContentType": "CanalDePedido", "DisplayText": texto, "Latest": True, "Published": True,
            "CanalDePedido": {"Tipo": {"Text": tipo}, "Url": {"Text": url}, "TextoBotao": {"Text": texto}, "Ordem": {"Value": ordem}, "Principal": {"Value": principal}, "Ativo": {"Value": ativo}}}

def tax_value(taxonomy_id, *term_ids):
    return {"TaxonomyContentItemId": taxonomy_id, "TermContentItemIds": list(term_ids)}

def media(path):
    return {"Paths": [path], "MediaTexts": ["Imagem ilustrativa de exemplo. Não é foto de uma loja real."]}

def loja(item_id, title, path, bairro, categorias, nivel, peso, destaque, preco, extra, channels, foto, autoriza, endereco, horas_texto="11:00-23:00", busca=""):
    return {"ContentItemId": item_id, "ContentType": "Loja", "DisplayText": title, **own(), "TitlePart": {"Title": title},
            "AutoroutePart": {"Path": path}, "MarkdownBodyPart": {"Markdown": f"**{title}** é fictícia. O pedido não acontece neste site."},
            "SeoMetaPart": {"Render": True, "MetaDescription": f"{title}, loja exemplo.", "Canonical": ""},
            "Loja": {"Endereco": {"Text": endereco}, "Bairro": tax_value(TAX_BAIRRO, bairro), "Categorias": tax_value(TAX_CATEGORIA, *categorias),
                     "FaixaPreco": tax_value(TAX_PRECO, preco), "DatasFestivas": tax_value(TAX_OCASIAO, *extra.get("ocasiao", [])),
                     "Experiencias": tax_value(TAX_EXPERIENCIA, *extra.get("experiencia", [])), "Embalagens": tax_value(TAX_EMBALAGEM, *extra.get("embalagem", [])),
                     "Eco": tax_value(TAX_ECO, *extra.get("eco", [])), "Dietas": tax_value(TAX_DIETA, *extra.get("dieta", [])),
                     "Horarios": tax_value(TAX_HORARIO, *extra.get("horario", [])), "Comodidades": tax_value(TAX_COMODIDADE, *extra.get("comodidade", [])),
                     "Nivel": tax_value(TAX_NIVEL, nivel), "NivelAposExpirar": tax_value(TAX_NIVEL, NIVEL["gratis"]),
                     "InicioNivel": {"Value": "2026-01-01T00:00:00Z"}, "FimNivel": {"Value": "2027-12-31T00:00:00Z"},
                     "PlanoMensal": {"Value": extra.get("plano", False)}, "InicioPlano": {"Value": "2026-01-01T00:00:00Z"},
                     "Logo": media("vitrine/loja-marca.jpg"), "Fotos": media(foto), "Ponto": {"Latitude": extra["lat"], "Longitude": extra["lng"]},
                     "AutorizaCitacao": {"Value": autoriza}, "PesoNivel": {"Value": peso}, "EmDestaque": {"Value": destaque}, "TextoBusca": {"Text": busca}},
            "Horario": horas(horas_texto), "Canais": {"ContentItems": channels}}

def stores(catalog):
    b, c = catalog["bairro"], catalog["categoria"]
    o, e, em, eco, d, h, co, p = (catalog[k] for k in ["ocasiao", "experiencia", "embalagem", "eco", "dieta", "horario", "comodidade", "preco"])
    return [
        loja(cid("vtlojaforno"), "Loja exemplo — Forno do Largo", "loja/forno-do-largo", b["copacabana"], [c["pizza"], c["brasileira"]], NIVEL["selo"], 40, True, p["30-a-60"], {"ocasiao": [o["dia-de-jogo"]], "experiencia": [e["familia"]], "embalagem": [em["para-presente"]], "eco": [eco["locais"]], "dieta": [d["vegetariano"]], "horario": [h["jantar"], h["almoco"]], "comodidade": [co["retirada"]], "plano": True, "lat": -22.9714, "lng": -43.1872}, [canal(cid("vtch01ifood"), "ifood", "https://example.com/pedido/forno-do-largo", 1, True, "Pedir pelo iFood"), canal(cid("vtch01zap"), "whatsapp", "21988887701", 2, False, "Chamar no WhatsApp"), canal(cid("vtch01site"), "site", "https://example.com/loja-exemplo/forno", 3, False, "Abrir o site")], "vitrine/loja-forno.jpg", True, "Rua Exemplar, 100", busca="Copacabana Pizza Brasileira R$$ (R$30–R$60) Dia de jogo Família Para presente Ingredientes locais Vegetariano Jantar Almoço Retirada no local"),
        loja(cid("vtlojafatia"), "Loja exemplo — Fatia da Esquina", "loja/fatia-da-esquina", b["copacabana"], [c["pizza"], c["hamburguer"]], NIVEL["desta"], 30, True, p["ate-30"], {"horario": [h["jantar"]], "experiencia": [e["a-dois"]], "lat": -22.9722, "lng": -43.1881}, [canal(cid("vtch02zap"), "whatsapp", "21988887702", 1, True, "Chamar no WhatsApp"), canal(cid("vtch02tel"), "telefone", "2133334402", 2, False, "Ligar")], "vitrine/loja-fatia.jpg", True, "Rua Exemplar, 220", busca="Copacabana Pizza Hambúrguer R$ (até R$30 por pessoa) Jantar A dois"),
        loja(cid("vtlojacalc"), "Loja exemplo — Forno da Calçada", "loja/forno-da-calcada", b["copacabana"], [c["pizza"]], NIVEL["funda"], 20, False, p["ate-30"], {"dieta": [d["vegano"]], "eco": [eco["reduz-desperdicio"]], "horario": [h["almoco"]], "lat": -22.9702, "lng": -43.1855}, [canal(cid("vtch03site"), "site", "https://example.com/loja-exemplo/calcada", 1, True, "Abrir o site")], "vitrine/loja-calcada.jpg", True, "Rua Exemplar, 18", busca="Copacabana Pizza R$ (até R$30 por pessoa) Vegano Reduz desperdício Almoço"),
        loja(cid("vtlojamarm"), "Loja exemplo — Marmita da Esquina", "loja/marmita-da-esquina", b["tijuca"], [c["marmita"], c["saudavel"]], NIVEL["gratis"], 10, False, p["ate-30"], {"horario": [h["almoco"]], "experiencia": [e["almoco-de-trabalho"]], "lat": -22.9258, "lng": -43.2368}, [canal(cid("vtch04food"), "99food", "https://example.com/pedido/marmita-da-esquina", 1, True, "Pedir pelo 99Food"), canal(cid("vtch04tel"), "telefone", "2133334404", 2, False, "Ligar"), canal(cid("vtch04keeta"), "keeta", "", 3, False, "Keeta", False)], "vitrine/loja-marmita.jpg", True, "Rua Exemplar, 440", busca="Tijuca Marmita Saudável R$ (até R$30 por pessoa) Almoço Almoço de trabalho"),
        loja(cid("vtlojaacai"), "Loja exemplo — Açaí do Quiosque", "loja/acai-do-quiosque", b["ipanema"], [c["acai-e-doces"]], NIVEL["funda"], 20, False, p["ate-30"], {"horario": [h["tarde"]], "lat": -22.9842, "lng": -43.2051}, [canal(cid("vtch05keeta"), "keeta", "https://example.com/pedido/acai-do-quiosque", 1, True, "Pedir pelo Keeta"), canal(cid("vtch05zap"), "whatsapp", "21988887705", 2, False, "Chamar no WhatsApp")], "vitrine/loja-acai.jpg", False, "Rua Exemplar, 90", busca="Ipanema Açaí e doces R$ (até R$30 por pessoa) Tarde"),
        loja(cid("vtlojacafe"), "Loja exemplo — Café da Calçada", "loja/cafe-da-calcada", b["leblon"], [c["padaria"], c["cafeteria"]], NIVEL["gratis"], 10, False, p["30-a-60"], {"horario": [h["cafe"]], "comodidade": [co["retirada"]], "lat": -22.9848, "lng": -43.224}, [canal(cid("vtch06site"), "site", "https://example.com/loja-exemplo/cafe", 1, True, "Abrir o site")], "vitrine/loja-cafe.jpg", True, "Rua Exemplar, 12", "07:00-12:00", busca="Leblon Padaria Cafeteria R$$ (R$30–R$60) Café da manhã Retirada no local"),
    ]

def pergunta(item_id, q, a):
    return {"ContentItemId": item_id, "ContentType": "Pergunta", "DisplayText": q, "Latest": True, "Published": True, "Pergunta": {"Pergunta": {"Text": q}, "Resposta": {"Text": a}}}

def posts(catalog):
    b, c = catalog["bairro"], catalog["categoria"]
    return [
        {"ContentItemId": cid("vtpostpizza"), "ContentType": "BlogPost", "DisplayText": "Post exemplo — Pizzas da vitrine em Copacabana", **own(),
         "TitlePart": {"Title": "Post exemplo — Pizzas da vitrine em Copacabana"}, "ContainedPart": {"ListContentItemId": BLOG, "Order": 0},
         "AutoroutePart": {"Path": "blog/post-exemplo-pizzas-copacabana"},
         "MarkdownBodyPart": {"Markdown": "Post exemplo, não é uma pauta publicada.\n\nAs pizzarias abaixo autorizaram aparecer na vitrine.\n\n[[lojas]]\n\nA ordem segue o nível da vitrine, sem ranking editorial."},
         "SeoMetaPart": {"Render": True, "MetaDescription": "Post exemplo sobre pizzas fictícias.", "Canonical": ""},
         "BlogPost": {"Bairro": tax_value(TAX_BAIRRO, b["copacabana"]), "Categorias": tax_value(TAX_CATEGORIA, c["pizza"]), "Pilar": {"Text": "Onde comer"}, "DataAtualizacao": {"Value": "2026-12-01T00:00:00Z"}, "Codigo": {"Text": "p01"}, "Campanha": {"Text": "blog_m1"}, "Menciona": {"ContentItemIds": [cid("vtlojaforno")]}},
         "Perguntas": {"ContentItems": [pergunta(cid("vtfaq01a"), "Este post é real?", "Não. É um post exemplo."), pergunta(cid("vtfaq01b"), "O site recebe o pedido?", "Não. O botão leva ao canal informado pela loja exemplo.")]}},
        {"ContentItemId": cid("vtpostmarm"), "ContentType": "BlogPost", "DisplayText": "Post exemplo — Marmita da semana na Tijuca", **own(),
         "TitlePart": {"Title": "Post exemplo — Marmita da semana na Tijuca"}, "ContainedPart": {"ListContentItemId": BLOG, "Order": 1},
         "AutoroutePart": {"Path": "blog/post-exemplo-marmita-tijuca"},
         "MarkdownBodyPart": {"Markdown": "Post exemplo sobre marmita fictícia.\n\n[[lojas]]\n\nConfira o horário informado pela loja."},
         "SeoMetaPart": {"Render": True, "MetaDescription": "Post exemplo sobre marmita fictícia.", "Canonical": ""},
         "BlogPost": {"Bairro": tax_value(TAX_BAIRRO, b["tijuca"]), "Categorias": tax_value(TAX_CATEGORIA, c["marmita"]), "Pilar": {"Text": "Guia"}, "DataAtualizacao": {"Value": "2026-12-01T00:00:00Z"}, "Codigo": {"Text": "p02"}, "Campanha": {"Text": "blog_m1"}, "Menciona": {"ContentItemIds": [cid("vtlojamarm")]}},
         "Perguntas": {"ContentItems": [pergunta(cid("vtfaq02a"), "A marmita existe?", "Não. A loja e o post são exemplos.")]}}]

def pages():
    seo = lambda text: {"Render": True, "MetaDescription": text, "Canonical": ""}
    return [
        {"ContentItemId": HOME, "ContentType": "Pagina", "DisplayText": "Início", **own(), "TitlePart": {"Title": "Início"}, "AutoroutePart": {"Path": "inicio", "SetHomepage": True}, "HtmlBodyPart": {"Html": "<p>Vitrine de exemplo.</p>"}, "SeoMetaPart": seo("Vitrine de delivery por bairro.")},
        {"ContentItemId": BUSCA, "ContentType": "Pagina", "DisplayText": "Busca", **own(), "TitlePart": {"Title": "Busca"}, "AutoroutePart": {"Path": "busca"}, "HtmlBodyPart": {"Html": "<p>Busca.</p>"}, "SeoMetaPart": seo("Busca de lojas exemplo.")},
        {"ContentItemId": SOBRE, "ContentType": "Pagina", "DisplayText": "Sobre", **own(), "TitlePart": {"Title": "Sobre"}, "AutoroutePart": {"Path": "sobre"}, "HtmlBodyPart": {"Html": "<p>Esta vitrine só apresenta lojas e os canais que elas informaram. Não há pagamento, entrega nem pedido dentro do site. As lojas com “Loja exemplo” no nome são fictícias.</p>"}, "SeoMetaPart": seo("O que a vitrine faz.")},
        {"ContentItemId": PRIV, "ContentType": "Pagina", "DisplayText": "Política de privacidade", **own(), "TitlePart": {"Title": "Política de privacidade"}, "AutoroutePart": {"Path": "privacidade"}, "HtmlBodyPart": {"Html": "<p>A localização é usada só no seu navegador para sugerir um bairro. A coordenada não é enviada ao servidor, não entra em métrica e não fica em log. O navegador pode guardar só o slug do bairro, no localStorage.</p><p>Cliques e visitas viram um contador agregado por loja ou post, dia, hora, tipo de evento, canal e origem. Não guardamos IP, navegador nem cookie de rastreamento.</p><p>O e-mail do moderador neste exemplo é o placeholder moderador@example.com.</p>"}, "SeoMetaPart": seo("Privacidade da vitrine.")},
        {"ContentItemId": BLOG, "ContentType": "Blog", "DisplayText": "Blog", **own(), "TitlePart": {"Title": "Blog"}, "AutoroutePart": {"Path": "blog"}, "SeoMetaPart": seo("Blog de exemplo.")},
    ]

def menu():
    def link(name, url):
        return {"ContentType": "LinkMenuItem", "ContentItemId": cid("vtmi" + name[:6]), "DisplayText": name, "LinkMenuItemPart": {"Name": name, "Url": url}}
    return {"ContentItemId": MENU, "ContentType": "Menu", "DisplayText": "Menu principal", **own(), "TitlePart": {"Title": "Menu principal"}, "AliasPart": {"Alias": "main-menu"}, "MenuPart": {},
            "MenuItemsListPart": {"MenuItems": [link("Início", "~/"), link("Busca", "~/busca"), link("Blog", "~/blog"), link("Sobre", "~/sobre"), link("Privacidade", "~/privacidade")]}}

def footer():
    return {"ContentItemId": FOOTER, "ContentType": "HtmlWidget", "DisplayText": "Aviso de independência", **own(),
            "HtmlBodyPart": {"Html": "<p>Vitrine independente. Não temos afiliação, parceria ou vínculo com iFood, 99Food, Keeta ou outras plataformas citadas. Os nomes aparecem só como o canal de pedido informado pela loja, em texto puro.</p>"},
            "LayerMetadata": {"Layer": "Always", "Zone": "Footer", "RenderTitle": False, "Position": 0}}

def workflow():
    def email(activity_id, y):
        return {"ActivityId": activity_id, "Name": "EmailTask", "X": 400, "Y": y, "IsStart": False, "Properties": {
            "Recipients": {"Expression": "moderador@example.com"}, "Cc": {"Expression": ""}, "Bcc": {"Expression": ""},
            "Author": {"Expression": ""}, "Sender": {"Expression": ""}, "ReplyTo": {"Expression": ""},
            "Subject": {"Expression": "Loja na vitrine: {{ Workflow.Input.ContentItem.DisplayText }}"}, "BodyFormat": 0,
            "TextBody": {"Expression": "Loja criada ou atualizada: {{ Workflow.Input.ContentItem.DisplayText }}. Se o SMTP estiver desligado, o fluxo só registra o erro."},
            "HtmlBody": {"Expression": ""}}}
    created, updated, log = "vtmailcreated000000000000", "vtmailupdated000000000000", "vtmaillog0000000000000000"
    return [
        {"WorkflowTypeId": "vtflowmail00000000000000", "Name": "Vitrine - avisar moderador", "IsEnabled": True, "IsSingleton": False, "LockTimeout": 0, "LockExpiration": 0, "DeleteFinishedWorkflows": True,
         "Activities": [
             {"ActivityId": "vtcreated000000000000000", "Name": "ContentCreatedEvent", "X": 0, "Y": 0, "IsStart": True, "Properties": {"ContentTypeFilter": ["Loja"]}},
             {"ActivityId": "vtupdated000000000000000", "Name": "ContentUpdatedEvent", "X": 0, "Y": 180, "IsStart": True, "Properties": {"ContentTypeFilter": ["Loja"]}},
             email(created, 0), email(updated, 180),
             {"ActivityId": log, "Name": "LogTask", "X": 700, "Y": 80, "IsStart": False, "Properties": {"LogLevel": 4, "Text": {"Expression": "Vitrine: e-mail ao moderador não saiu. Placeholder: moderador@example.com."}}}],
         "Transitions": [
             {"SourceActivityId": "vtcreated000000000000000", "SourceOutcomeName": "Done", "DestinationActivityId": created},
             {"SourceActivityId": "vtupdated000000000000000", "SourceOutcomeName": "Done", "DestinationActivityId": updated},
             {"SourceActivityId": created, "SourceOutcomeName": "Failed", "DestinationActivityId": log},
             {"SourceActivityId": updated, "SourceOutcomeName": "Failed", "DestinationActivityId": log}]},
        {"WorkflowTypeId": "vtflowexpira000000000000", "Name": "Vitrine - expirar nível", "IsEnabled": True, "IsSingleton": True, "LockTimeout": 0, "LockExpiration": 0, "DeleteFinishedWorkflows": False,
         "Activities": [
             {"ActivityId": "vttimer0000000000000000", "Name": "TimerEvent", "X": 0, "Y": 0, "IsStart": True, "Properties": {"CronExpression": "20 * * * *", "UseLocalTime": True}},
             {"ActivityId": "vtexpira000000000000000", "Name": "ExpirarNivelTask", "X": 300, "Y": 0, "IsStart": False, "Properties": {}},
             {"ActivityId": "vtlogexp000000000000000", "Name": "LogTask", "X": 600, "Y": 0, "IsStart": False, "Properties": {"LogLevel": 2, "Text": {"Expression": "Vitrine: níveis expirados atualizados."}}}],
         "Transitions": [
             {"SourceActivityId": "vttimer0000000000000000", "SourceOutcomeName": "Done", "DestinationActivityId": "vtexpira000000000000000"},
             {"SourceActivityId": "vtexpira000000000000000", "SourceOutcomeName": "Done", "DestinationActivityId": "vtlogexp000000000000000"}]},
        {"WorkflowTypeId": "vtflowlojista00000000000", "Name": "Vitrine - papel Lojista no cadastro", "IsEnabled": True, "IsSingleton": False, "LockTimeout": 0, "LockExpiration": 0, "DeleteFinishedWorkflows": True,
         "Activities": [
             {"ActivityId": "vtuser000000000000000000", "Name": "UserCreatedEvent", "X": 0, "Y": 0, "IsStart": True, "Properties": {}},
             {"ActivityId": "vtscript0000000000000000", "Name": "ScriptTask", "X": 280, "Y": 0, "IsStart": False, "Properties": {
                 "AvailableOutcomes": ["Lojista"],
                 "Script": {"Expression": "var admin = false; var user = input('User'); if (user && user.RoleNames && user.RoleNames.Contains('Administrator')) { admin = true; } if (!admin) { setOutcome('Lojista'); }"}}},
             {"ActivityId": "vtrole000000000000000000", "Name": "AssignUserRoleTask", "X": 560, "Y": 0, "IsStart": False, "Properties": {"UserName": {"Expression": "{{ Workflow.Input.User.UserName }}"}, "RoleName": {"Expression": "Lojista"}}}],
         "Transitions": [
             {"SourceActivityId": "vtuser000000000000000000", "SourceOutcomeName": "Done", "DestinationActivityId": "vtscript0000000000000000"},
             {"SourceActivityId": "vtscript0000000000000000", "SourceOutcomeName": "Lojista", "DestinationActivityId": "vtrole000000000000000000"}]}]

def templates():
    mapping = {"Layout": "Layout.liquid", "Content__Pagina": "Content__Pagina.liquid", "Content__Loja": "Content__Loja.liquid",
               "Content_Summary__Loja": "Content_Summary__Loja.liquid", "Content__Blog": "Content__Blog.liquid",
               "Content__BlogPost": "Content__BlogPost.liquid", "VitrineCombinacao": "VitrineCombinacao.liquid"}
    termo_body = (TEMPLATES / "Content__Termo.liquid").read_text()
    result = {}
    for name, filename in mapping.items():
        text = (TEMPLATES / filename).read_text()
        for key, value in IDS.items():
            text = text.replace(f"__{key}__", value)
        result[name] = {"Description": name, "Content": text}
    for name in ["Bairro", "Categoria", "FaixaPreco", "DataFestiva", "Experiencia", "Embalagem", "Eco", "Dieta", "HorarioRefeicao", "Comodidade"]:
        text = termo_body
        for key, value in IDS.items():
            text = text.replace(f"__{key}__", value)
        result[f"Content__{name}"] = {"Description": name, "Content": text}
    return result

def media_step():
    files = []
    for name in ["loja-forno.jpg", "loja-fatia.jpg", "loja-calcada.jpg", "loja-marmita.jpg", "loja-acai.jpg", "loja-cafe.jpg", "loja-marca.jpg"]:
        files.append({"TargetPath": f"vitrine/{name}", "Base64": base64.b64encode((MEDIA / name).read_bytes()).decode("ascii")})
    return {"name": "media", "Files": files}

def vitrine_recipe(documents):
    types, parts = content_model()
    features = ["OrchardCore.HomeRoute", "OrchardCore.Admin", "OrchardCore.Diagnostics", "OrchardCore.Features", "OrchardCore.Navigation", "OrchardCore.Recipes", "OrchardCore.Resources", "OrchardCore.Roles", "OrchardCore.Security", "OrchardCore.Settings", "OrchardCore.Themes", "OrchardCore.Users", "OrchardCore.Users.Registration", "OrchardCore.Alias", "OrchardCore.Autoroute", "OrchardCore.Html", "OrchardCore.Markdown", "OrchardCore.ContentFields", "OrchardCore.ContentFields.Indexing.SQL", "OrchardCore.ContentPreview", "OrchardCore.Contents", "OrchardCore.ContentTypes", "OrchardCore.Flows", "OrchardCore.Widgets", "OrchardCore.Lists", "OrchardCore.Liquid", "OrchardCore.Media", "OrchardCore.Menu", "OrchardCore.Queries", "OrchardCore.Queries.Sql", "OrchardCore.Title", "OrchardCore.Templates", "OrchardCore.Taxonomies", "OrchardCore.Seo", "OrchardCore.Sitemaps", "OrchardCore.Feeds", "OrchardCore.Scripting", "OrchardCore.Workflows", "OrchardCore.Workflows.Http", "OrchardCore.Workflows.Timers", "OrchardCore.Email", "OrchardCore.Email.Smtp", "OrchardCore.AuditTrail", "OrchardCore.Indexing", "OrchardCore.Lucene", "OrchardCore.Search", "OrchardCore.Layers", "OrchardCore.Rules", "OrchardCore.Spatial", "OrchardCore.Localization", "TheAdmin", "TheTheme", "SafeMode", "Legos.Vitrine"]
    paths = [term.get("AutoroutePart", {}).get("Path") for doc in documents for term in doc["TaxonomyPart"]["Terms"] if term.get("AutoroutePart", {}).get("Path")]
    return {"name": "Vitrine", "displayName": "Vitrine de lojas", "description": "Modelo reutilizável. Não monta o site sozinha.", "author": "Legos", "version": "1.0.0", "issetuprecipe": False, "categories": ["conteudo"], "tags": ["vitrine"], "steps": [
        {"name": "feature", "enable": features},
        {"name": "ContentDefinition", "ContentTypes": types, "ContentParts": parts},
        {"name": "queries", "Queries": [
            {"Source": "Sql", "Name": "LojasPorTermo", "ReturnContentItems": True, "Schema": "{\"type\":\"ContentItem\"}", "Template": "SELECT c.DocumentId FROM ContentItemIndex c INNER JOIN TaxonomyIndex t ON t.DocumentId = c.DocumentId WHERE t.TermContentItemId = @termId AND c.ContentType = 'Loja' AND c.Published = 1 AND c.Latest = 1 AND t.Published = 1 ORDER BY c.DisplayText LIMIT @limit:60"},
            {"Source": "Sql", "Name": "LojasPublicadas", "ReturnContentItems": True, "Schema": "{\"type\":\"ContentItem\"}", "Template": "SELECT DocumentId FROM ContentItemIndex WHERE ContentType = 'Loja' AND Published = 1 AND Latest = 1 ORDER BY DisplayText LIMIT @limit:24"},
            {"Source": "Sql", "Name": "PostsRecentes", "ReturnContentItems": True, "Schema": "{\"type\":\"ContentItem\"}", "Template": "SELECT DocumentId FROM ContentItemIndex WHERE ContentType = 'BlogPost' AND Published = 1 AND Latest = 1 ORDER BY PublishedUtc DESC LIMIT @limit:20"},
            {"Source": "Lucene", "Name": "BuscaLojas", "ReturnContentItems": True, "Schema": "{\"type\":\"ContentItem\"}", "Properties": {"LuceneQueryMetadata": {"Index": "Lojas", "Template": "{\n  \"query\": {\"query_string\": {\"default_field\": \"Content.ContentItem.FullText\", \"query\": \"{{ q }}\"}},\n  \"size\": 30\n}"}}},
        ]},
        {"name": "CreateOrUpdateIndexProfile", "indexes": [{"IndexName": "Lojas", "ProviderName": "Lucene", "Type": "Content", "Name": "Lojas", "IndexLatest": False, "Culture": "any", "IndexedContentTypes": ["Loja"], "Properties": {"LuceneIndexMetadata": {"StoreSourceData": False, "AnalyzerName": "standardanalyzer"}, "ContentIndexMetadata": {"IndexLatest": False, "IndexedContentTypes": ["Loja"], "Culture": "any"}, "LuceneIndexDefaultQueryMetadata": {"DefaultVersion": "LUCENE_30", "QueryAnalyzerName": "standardanalyzer", "AllowLuceneQueries": False, "DefaultSearchFields": ["Content.ContentItem.FullText"]}}}]},
        {"name": "Roles", "Roles": [
            {"Name": "Anonymous", "Description": "Visitante", "PermissionBehavior": "Replace", "Permissions": ["ViewContent", "QueryLuceneLojasIndex"]},
            {"Name": "Authenticated", "Description": "Autenticado", "PermissionBehavior": "Replace", "Permissions": ["ViewContent", "QueryLuceneLojasIndex"]},
            {"Name": "Lojista", "Description": "Edita a própria loja, sem publicar.", "PermissionBehavior": "Replace", "Permissions": ["AccessAdminPanel", "ViewContent", "EditOwn_Loja", "PreviewOwn_Loja", "DeleteOwn_Loja", "ListContent_Loja", "ManageOwnMediaContent"]},
            {"Name": "Moderador", "Description": "Publica lojas e edita atributos.", "PermissionBehavior": "Replace", "Permissions": ["AccessAdminPanel", "ViewContent", "View_Loja", "Edit_Loja", "Publish_Loja", "Delete_Loja", "Preview_Loja", "ListContent_Loja", "Edit_BlogPost", "Publish_BlogPost", "Delete_BlogPost", "Preview_BlogPost", "ListContent_BlogPost", "ManageMediaContent", "ManageTaxonomy", "ViewAuditTrail", "ManageVitrineMetrics"]},
        ]},
        {"name": "WorkflowType", "data": workflow()},
        {"name": "content", "data": documents},
        {"name": "Sitemaps", "Data": [{"$type": "OrchardCore.Sitemaps.Models.Sitemap, OrchardCore.Sitemaps.Abstractions", "SitemapId": "vtsitemap000000000000000", "Name": "Sitemap", "Enabled": True, "Path": "sitemap.xml", "SitemapSources": [
            {"$type": "OrchardCore.Sitemaps.Models.ContentTypesSitemapSource, OrchardCore.Sitemaps.Abstractions", "Id": "vtsrcstores00000000000000", "IndexAll": False, "LimitItems": False, "ChangeFrequency": 0, "Priority": 5, "ContentTypes": [{"ContentTypeName": name, "ChangeFrequency": 0, "Priority": 5} for name in ["Loja", "Blog", "BlogPost", "Pagina"]]},
            *[{"$type": "OrchardCore.Sitemaps.Models.CustomPathSitemapSource, OrchardCore.Sitemaps.Abstractions", "Id": f"vtsm{i:022d}", "Path": path, "ChangeFrequency": 0, "Priority": 5} for i, path in enumerate(paths)]
        ]}]},
    ]}

def product_recipe(catalog):
    return {"name": "PedeUmIfood", "displayName": "Pede Um Ifood", "description": "Vitrine de delivery de exemplo. Roda a recipe Vitrine e acrescenta tema, páginas, lojas fictícias e posts exemplo.", "author": "Legos", "version": "1.0.0", "issetuprecipe": True, "categories": ["produtos"], "tags": ["vitrine"], "steps": [
        {"name": "recipes", "Values": [{"executionid": "PedeUmIfood", "name": "Vitrine"}]},
        {"name": "themes", "admin": "TheAdmin", "site": "TheTheme"},
        {"name": "layers", "Layers": [{"Name": "Always", "Description": "Sempre", "LayerRule": {"ConditionId": "vtlayersempre000000000000", "Conditions": [{"$type": "OrchardCore.Rules.Models.BooleanCondition, OrchardCore.Rules", "Name": "BooleanCondition", "Value": True, "ConditionId": "vtlayersemprecond00000000"}]}}]},
        media_step(),
        {"name": "content", "data": pages() + [menu(), footer()] + posts(catalog) + stores(catalog)},
        {"name": "Templates", "Templates": templates()},
        {"name": "settings", "HomeRoute": {"Action": "Display", "Controller": "Item", "Area": "OrchardCore.Contents", "ContentItemId": HOME}, "LocalizationSettings": {"DefaultCulture": "pt-BR", "SupportedCultures": ["pt-BR"]}, "RegistrationSettings": {"UsersMustValidateEmail": False, "UsersAreModerated": False, "UseSiteTheme": True}, "LayerSettings": {"Zones": ["Content", "Footer", "Header"]}, "SitemapsRobotsSettings": {"IncludeSitemaps": True}, "SearchSettings": {"DefaultIndexProfileName": "Lojas", "Placeholder": "Buscar loja", "PageTitle": "Busca"}},
        {"name": "RebuildIndex", "includeAll": False, "indexNames": ["Lojas"]},
    ]}

def main():
    documents, catalog = seeded_terms()
    VITRINE_OUT.write_text(json.dumps(vitrine_recipe(documents), ensure_ascii=False, indent=2), encoding="utf-8")
    PRODUCT_OUT.write_text(json.dumps(product_recipe(catalog), ensure_ascii=False, indent=2), encoding="utf-8")
    print(VITRINE_OUT.stat().st_size, PRODUCT_OUT.stat().st_size)

if __name__ == "__main__":
    main()
