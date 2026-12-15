"""Cria o banco de TESTE com produtos FICTÍCIOS (nunca copia nem lê o banco de produção).

Uso:  python ferramentas/criar_dados_ficticios.py [pasta]      (padrão: dados-teste ao lado do painel)
A pasta recebe banco.db (com a marca de dados fictícios) e config.json (com "ambiente": "ficticio", sem credenciais).
Se a pasta já tiver um banco SEM a marca (por exemplo uma cópia antiga do banco real), o programa recusa e avisa.
"""
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pasta = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "dados-teste"))
os.makedirs(pasta, exist_ok=True)

os.environ["PAINEL_MODO"] = "teste"            # trava: nada daqui toca em loja real
os.environ["PAINEL_DB"] = os.path.join(pasta, "banco.db")
os.environ["PAINEL_CONFIG"] = os.path.join(pasta, "config.json")
for var in ("NUVEMSHOP_ACCESS_TOKEN", "NUVEMSHOP_STORE_ID", "IFOOD_CLIENT_ID", "IFOOD_CLIENT_SECRET", "PAINEL_SENHA"):
    os.environ.pop(var, None)

cfg = os.environ["PAINEL_CONFIG"]
if not os.path.exists(cfg):
    with open(cfg, "w", encoding="utf-8") as f:
        json.dump({"ambiente": "ficticio"}, f)

sys.path.insert(0, BASE)
import painel as P  # noqa: E402  (precisa vir depois de definir as variáveis acima)

con = P.conectar()        # recusa banco com produtos e sem a marca de fictício
try:
    if con.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]:
        print("Banco de teste fictício já existe: nada foi alterado.")
    else:
        grupos = ["Embalagens", "Descartáveis", "Limpeza", "Papelaria"]
        for i in range(1, 41):
            ean = f"2000000{i:06d}"
            con.execute("INSERT INTO produtos(sku, gz_codigo, ean, ean_norm, nome, grupo, estoque, preco, ativo) "
                        "VALUES(?,?,?,?,?,?,?,?,1)",
                        (f"FIC{i:03d}", str(900000 + i), ean, ean.lstrip("0"), f"PRODUTO FICTICIO {i:02d}",
                         grupos[i % 4], None if i % 5 == 0 else i % 17, round(3 + (i % 9) * 1.5, 2)))
        con.commit()
        print("Banco de teste criado com 40 produtos fictícios em", pasta)
finally:
    con.close()
