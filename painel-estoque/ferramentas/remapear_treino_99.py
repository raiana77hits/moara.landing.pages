# -*- coding: utf-8 -*-
"""Converte static/n99_treino.csv dos 14 rotulos antigos para as 29 categorias da 99 (11/12/2026).
O rotulo antigo serve de contexto: as regras de palavra-chave sao aplicadas dentro dele."""
import csv, re, sys, unicodedata, collections

def _bate(n, chaves):
    """Cada chave é um trecho simples ou, com o prefixo re:, uma expressão regular."""
    for k in chaves:
        if k.startswith("re:"):
            if re.search(k[3:], n):
                return True
        elif k in n:
            return True
    return False


def nrm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))

LIMPEZA = [
    (["saco para lixo", "saco de lixo", "sacos de lixo", "saco lixo"], "Sacos de Lixo"),
    (["kraft/tampa"], "Embalagens para Alimentos"),
    (["papel antiad", "cook paper", "papel manteiga", "filme pvc", "filme de pvc"], "Embalagens para Alimentos"),
    (["touca de banho", "touca banho"], "Higiene e Cuidado Pessoal"),
    (["lixeira", "cesto de pedal", "cesto telado"], "Utilidades Domesticas"),
    (["passadeira"], "Utilidades Domesticas"),
    (["pedra sanitaria", "inseticida", "odorizador", "desodorizador", "mata barata", "mata mosca",
      "mata inseto", "isca", "naftalina", "aromatizador", "bom ar", "repelente", "raid", "espiral"], "Odorizadores e Inseticidas"),
    (["luva", "mascara", "touca", "avental", "oculos de protecao", "protetor auricular",
      "pro pe", "propé", "propes", "bota de seguranca", "capa de chuva"], "Luvas e EPIs"),
    (["esponja", "pano", "flanela", "microfibra", "palha de aco", "la de aco", "bucha",
      "perfex", "saco alvejado", "estopa"], "Esponjas e Panos"),
    (["vassoura", "rodo", "balde", "pa de lixo", "mop", "esfregao", "escova",
      "cabo de aluminio", "cabo para vassoura", "cabo extensor", "varre"], "Vassouras Rodos e Baldes"),
    (["amaciante", "tira mancha", "tira-mancha", "tiramanchas", "tira manchas", "alvejante", "vanish",
      "percarbonato", "sabao", "omo", "varal", "cabide", "pregador", "anil", "azulante",
      "goma", "roupas brancas", "lava roupas", "lava-roupas", "cesto para roupas", "cesto de roupa"], "Lavanderia"),
    (["agua sanitaria", "cloro", "desinfetante", "multiuso", "limpador", "desengordurante",
      "detergente", "alcool", "lustra", "brilha", "cera", "sapolio", "saponaceo", "limpa vidro",
      "veja", "azulim", "removedor", "soda", "amoniaco", "pulverizador", "limpa", "assepsia", "asseptegel"], "Limpeza Geral"),
]

COZINHA = [
    (["descartavel", "isopor"], None),
    (["churrasco", "espeto", "carvao", "grelha", "grill", "churrasqueira", "acendedor"], "Churrasco"),
    (["panela", "frigideira", "cacarola", "caldeirao", "assadeira", "leiteira", "chaleira",
      "pressao", "forma de silicone", "forma de bolo", "forminha de bolo", "wok", "pudim", "marinex"], "Panelas e Assadeiras"),
    (["prato", "copo", "xicara", "taca", "caneca", "tigela", "travessa", "jarra", "long drink",
      "bowl", "sousplat", "bandeja", "toalha americana", "porta copo"], "Pratos Copos e Xicaras"),
    (["garfo", "faca ", "faca de", "faqueiro", "talher", "colher", "pegador", "escumadeira",
      "concha", "faca"], "Talheres e Pegadores"),
    (["ralador", "ralinho", "peneira", "escorredor", "abridor", "lavador de arroz", "funil",
      "porta frios", "rolo de massa", "espremedor", "amassador", "batedor", "moedor",
      "descascador", "cortador", "tabua", "medidor", "coador", "saleiro", "pilao", "fouet",
      "espatula", "forma ", "garrafa termica", "potes", "pote"], "Utensilios de Cozinha"),
    (["bacia", "ralo para pia", "ralo p/ pia", "ralo de pia", "rodo para pia", "rodo de pia",
      "tampa p/assento", "gancho"], "Utilidades Domesticas"),
    (["cortador de unha", "squeeze"], None),
]

EMBALAGENS = [
    (["saco para lixo", "saco de lixo", "saco lixo"], "Sacos de Lixo"),
    (["sacola de presente", "bandeirola", "sacola de papel presente"], "Festas e Decoracao"),
    (["necessaire"], "Utilidades Domesticas"),
    (["marmita", "marmitex"], "Marmitas e Marmitex"),
    (["forminha", "blister", "caixa para doce", "caixa sem visor", "caixa de doce", "pote coracao",
      "confeitar", "cone trufa", "papel chumbo", "caixa para bolo", "caixa p/ bolo", "caixa p/bolo",
      "caixa de papelao p/bolo", "caixa para bombom", "saquinho para doce"], "Forminhas e Embalagens para Doces"),
    (["sacola", "bobina", "saco plastico", "saco zip", "saco transp", "saco de papel", "saco delivery",
      "saco de pastel", "saco pastel", "saco a vacuo", "saco para assados", "saco kraft", "saco para confeitar",
      "saco para freezer", "saco com lacre", "saco para talheres", "saco de papel pipoca", "saco para pao",
      "saco mix", "hamburgao", "hot dog", "saco"], "Sacos Sacolas e Bobinas"),
    (["embalagem para", "caixa para esfiha", "caixa de papelao", "caixa para", "bandeja", "pote",
      "filme pvc", "filme de pvc", "papel manteiga", "papel antiad", "garrafa", "assadeira", "caixa de isopor",
      "copo", "tampa", "galvanotek", "thermoprat"], "Embalagens para Alimentos"),
]

CASA = [
    (["varal", "cabide", "pregador", "cesto telado", "cesto para roupas", "cesto de roupa",
      "cesto color para roupas"], "Lavanderia"),
    (["filme de pvc", "filme pvc", "caixa para bolo", "caixa de isopor", "papel manteiga"], "Embalagens para Alimentos"),
    (["barbear", "porta escova", "frasco p viagem", "frasco para viagem", "escova de dente",
      "espelho de bolso", "pente"], "Higiene e Cuidado Pessoal"),
    (["brinquedo", "pistola lanca agua", "lanca agua", "bola ", "boneca", "carrinho de brinquedo",
      "cofrinho"], "Brinquedos e Lazer"),
    (["pet", "caes", "cachorro", "gato", "racao", "mordedor", "coleira"], None),
    (["organizador", "organizadora", "caixa org", "pote", "bomboniere", "porta frios", "porta temperos",
      "kit pote", "potes"], "Potes e Organizadores"),
    (["lixeira", "tapete", "guarda chuva", "guarda-chuva", "mala", "espelho", "carrinho de feira",
      "fruteira", "balanca", "forro de armario", "varao", "capa para", "capa de", "gancho",
      "cesto", "porta ", "banqueta", "cadeira", "mesa", "escada", "ventilador", "rede"], "Utilidades Domesticas"),
]

MERCEARIA = [
    (["moedor"], "Utensilios de Cozinha"),
    (["filtro de papel", "coador"], "Utensilios de Cozinha"),
    (["gen.", "mg c/", "comprimido", "dipirona", "cefalexina", "paracetamol"], None),
    (["bala", "chicle", "chiclete", "pastilha", "chocolate", "bombom", "pipoca", "pe de moleque",
      "pacoca", "cocada", "maria mole", "doce de", "quebra queixo", "drops", "marshmallow",
      "salgadinho", "biscoito", "trident", "fini", "ovo surpresa", "brigadeiro", "docigoma",
      "goma", "halls", "mentos", "wafer", "pirulito", "caramelo", "doce leite", "amendoim",
      "skittles", "garoto", "nissin", "chokito", "kit kat", "talento", "toddynho", "look",
      "rolha", "guimaraes", "itamar", "casarao", "iceali", "paco", "snack", "chips", "fandangos",
      "cheetos", "elma chips"], "Doces Balas e Snacks"),
    (["refrigerante", "agua mineral", "bebida lactea", "acucar", "sal ", "sal ref", "molho",
      "corante", "ovos", "farinha", "oleo", "cafe", "achocolatado", "leite", "arroz", "feijao",
      "macarrao", "tempero", "vinagre", "suco", "cerveja", "energetico", "cha ", "agua com gas",
      "agua sem gas", "seara", "coca-cola", "guarana"], "Mercearia"),
]

DESCARTAVEIS = [
    (["papel manteiga", "assadeira"], "Embalagens para Alimentos"),
    # \b evita que "Cristalcopo" conte como copo e "Faca Facil" (marca) como faca
    (["re:\\bprato", "re:\\bgarfo", "re:\\bcolher", "re:\\btalher", "re:\\bpalito",
      "re:\\bfaca\\b", "re:\\bfacas\\b", "re:\\bpote"], "Pratos e Talheres Descartaveis"),
    (["re:\\bcopo", "re:\\btampa", "re:\\btaca", "mexedor", "canudo"], "Copos e Tampas Descartaveis"),
]

SIMPLES = {
    "Papelaria": "Papelaria e Material Escolar",
    "Brinquedos": "Brinquedos e Lazer",
    "Materiais de construção": "Materiais de Construcao",
    "Papel Higiênico Toalhas e Guardanapos": "Papel Higienico Toalhas e Guardanapos",
    "Eletrônicos e Pilhas": "Eletronicos e Pilhas",
    "Higiene e Cuidado Pessoal": "Higiene e Cuidado Pessoal",
    "Marmitas e Marmitex": "Marmitas e Marmitex",
    "Festas": "Festas e Decoracao",
}
REGRAS = {
    "Limpeza e Lavanderia": LIMPEZA, "Cozinha e Mesa": COZINHA, "Embalagens": EMBALAGENS,
    "Casa e Utilidades": CASA, "Mercearia e Doces": MERCEARIA, "Descartáveis": DESCARTAVEIS,
}

# nomes oficiais (com acento) das 29, indexados pela forma sem acento
OFICIAIS = ["Limpeza Geral", "Lavanderia", "Vassouras Rodos e Baldes", "Esponjas e Panos", "Sacos de Lixo",
    "Luvas e EPIs", "Odorizadores e Inseticidas", "Utensílios de Cozinha", "Panelas e Assadeiras",
    "Pratos Copos e Xícaras", "Talheres e Pegadores", "Churrasco", "Utilidades Domésticas",
    "Potes e Organizadores", "Embalagens para Alimentos", "Sacos Sacolas e Bobinas",
    "Forminhas e Embalagens para Doces", "Marmitas e Marmitex", "Copos e Tampas Descartáveis",
    "Pratos e Talheres Descartáveis", "Papel Higiênico Toalhas e Guardanapos", "Papelaria e Material Escolar",
    "Mercearia", "Doces Balas e Snacks", "Higiene e Cuidado Pessoal", "Festas e Decoração",
    "Brinquedos e Lazer", "Eletrônicos e Pilhas", "Materiais de Construção"]
POR_NRM = {nrm(c): c for c in OFICIAIS}

GLOBAIS = [(["re:\\bluva", "re:\\bluvas"], "Luvas e EPIs")]


def nova(nome, antiga):
    for chaves, destino in GLOBAIS:
        if _bate(nrm(nome), chaves):
            return POR_NRM[nrm(destino)]
    if antiga in SIMPLES:
        return POR_NRM[nrm(SIMPLES[antiga])]
    n = nrm(nome)
    for chaves, destino in REGRAS.get(antiga, []):
        if _bate(n, chaves):
            return POR_NRM[nrm(destino)] if destino else None
    return None

ent, saida, fora = sys.argv[1], sys.argv[2], collections.Counter()
linhas, contagem = [], collections.Counter()
with open(ent, encoding="utf-8", newline="") as f:
    for l in csv.DictReader(f):
        c = nova(l["nome"], l["categoria"])
        if c:
            linhas.append({"nome": l["nome"], "categoria": c})
            contagem[c] += 1
        else:
            fora[l["categoria"]] += 1
with open(saida, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, ["nome", "categoria"])
    w.writeheader()
    w.writerows(linhas)
print("aproveitados:", len(linhas), "de", len(linhas) + sum(fora.values()))
print("\ndescartados por rotulo antigo:")
for k, v in fora.most_common():
    print(" ", v, k)
print("\npor categoria nova:")
for c in OFICIAIS:
    print("  %4d  %s" % (contagem[c], c))
