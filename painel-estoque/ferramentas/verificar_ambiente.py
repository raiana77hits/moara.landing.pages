"""Verificação de segurança do ambiente de TESTE (roda no Windows ou no Linux). Usa só dados fictícios.

Roda DENTRO do ambiente que o iniciar-teste.bat montou e confere, ponto a ponto, que:
modo = teste, sem chaves de loja, banco e config fictícios, internet bloqueada, gravação fora da pasta bloqueada,
rotinas automáticas desligadas, servidor só neste computador.
Nada é enviado a loja nenhuma: os testes de rede usam endereços que a trava recusa antes de sair do programa.
Saída: lista OK/FALHA, relatório em dados-teste/verificacao.txt e código de saída 0 (tudo certo) ou 1 (algo falhou).
"""
import json
import os
import sys
import threading

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDENCIAIS = ["NUVEMSHOP_ACCESS_TOKEN", "NUVEMSHOP_STORE_ID", "NUVEMSHOP_USER_AGENT", "IFOOD_CLIENT_ID",
               "IFOOD_CLIENT_SECRET", "IFOOD_MERCHANT_ID", "IFOOD_TEST_CLIENT_ID", "IFOOD_TEST_CLIENT_SECRET",
               "N99_APP_ID", "PAINEL_SENHA", "PAINEL_BACKUP_EXTRA"]
resultados = []


def confere(nome, condicao, detalhe=""):
    resultados.append((bool(condicao), nome + (f" ({detalhe})" if detalhe and not condicao else "")))


# 1) ambiente que o .bat deixou (antes de importar o painel)
confere("PAINEL_MODO é 'teste'", os.environ.get("PAINEL_MODO") == "teste", "valor: " + str(os.environ.get("PAINEL_MODO")))
confere("nenhuma chave de loja no ambiente", not [v for v in CREDENCIAIS if os.environ.get(v)],
        ", ".join(v for v in CREDENCIAIS if os.environ.get(v)))
confere("servidor só neste computador", os.environ.get("PAINEL_HOST", "127.0.0.1") == "127.0.0.1",
        "PAINEL_HOST=" + str(os.environ.get("PAINEL_HOST")))
confere("não há endereço alternativo de API", not os.environ.get("NUVEMSHOP_API_BASE") and not os.environ.get("IFOOD_API_BASE"))

sys.path.insert(0, BASE)
try:
    import painel as P
except SystemExit as e:                      # o próprio painel recusou o ambiente
    print("FALHA - o painel recusou iniciar neste ambiente:", e)
    sys.exit(1)

pasta = os.path.realpath(os.path.dirname(P.DB_PATH))
confere("painel está em modo teste", P.MODO == "teste", P.MODO)
confere("banco dentro de uma pasta 'dados-teste'", os.path.basename(pasta).startswith("dados-teste"), pasta)
confere("config na mesma pasta de teste", os.path.realpath(os.path.dirname(P.CONFIG_PATH)) == pasta)
confere("banco de produção da pasta do painel NÃO é o usado",
        os.path.realpath(P.DB_PATH) != os.path.realpath(os.path.join(BASE, "banco.db")))

# 2) dados fictícios
con = P.conectar()
try:
    marca = con.execute("SELECT valor FROM meta WHERE chave='ambiente_ficticio'").fetchone()
    nomes = [r[0] for r in con.execute("SELECT nome FROM produtos")]
    confere("banco tem a marca de dados fictícios", bool(marca))
    confere("todos os produtos são fictícios", bool(nomes) and all(n.startswith("PRODUTO FICTICIO") for n in nomes),
            f"{len(nomes)} produtos")
finally:
    con.close()
with open(P.CONFIG_PATH, encoding="utf-8") as f:
    cfg = json.load(f)
confere("config só tem a marca de fictício e nenhuma credencial", cfg == {"ambiente": "ficticio"},
        "chaves: " + ", ".join(sorted(cfg)))

# 3) internet bloqueada (as tentativas são recusadas ANTES de qualquer conexão)
import socket  # noqa: E402
import urllib.request  # noqa: E402
for nome, f in (("API da Nuvemshop", lambda: P.abrir_url(urllib.request.Request("https://api.tiendanube.com/v1/x"), 3)),
                ("API do iFood", lambda: P.abrir_url(urllib.request.Request("https://merchant-api.ifood.com.br/x"), 3)),
                ("endereço IP público", lambda: socket.create_connection(("203.0.113.9", 80), 3)),
                ("consulta de nome (DNS)", lambda: socket.getaddrinfo("api.99food.com.br", 443))):
    try:
        f()
        confere(f"internet bloqueada: {nome}", False, "a conexão NÃO foi bloqueada")
    except P.BloqueioExterno:
        confere(f"internet bloqueada: {nome}", True)
    except Exception as e:      # noqa: BLE001
        confere(f"internet bloqueada: {nome}", False, type(e).__name__)

# 4) gravação fora da pasta de teste bloqueada
alvo = os.path.join(os.path.dirname(pasta), "ray_verificacao_nao_deve_existir.tmp")
try:
    open(alvo, "w").close()
    confere("gravação fora da pasta de teste bloqueada", False, "o arquivo foi criado")
    os.remove(alvo)
except P.BloqueioEscrita:
    confere("gravação fora da pasta de teste bloqueada", not os.path.exists(alvo))

# 5) rotinas automáticas desligadas
t = threading.Thread(target=P._rotina_pedidos, daemon=True)
t.start()
t.join(3)
confere("leitura automática de pedidos desligada", not t.is_alive())

# 6) credencial real não entra
try:
    P._gravar_config({"nuvemshop_token": "token-que-nao-e-ficticio"})
    confere("credencial real não é aceita no config", False, "foi aceita")
except ValueError:
    confere("credencial real não é aceita no config", True)

# relatório
linhas = [("OK    - " if ok else "FALHA - ") + n for ok, n in resultados]
tudo = all(ok for ok, _ in resultados)
linhas.append("")
linhas.append("RESULTADO: " + ("TUDO CERTO, ambiente de teste seguro." if tudo else "FALHOU. NÃO use este ambiente."))
print("\n".join(linhas))
with open(os.path.join(pasta, "verificacao.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(linhas) + "\n")
sys.exit(0 if tudo else 1)
