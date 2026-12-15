"""Testes de caracterização: fixam o comportamento atual (dados fictícios) para detectar regressões."""
import unittest

from _util import rodar


class Banco(unittest.TestCase):
    def test_banco_novo_sobe_e_resumo_funciona(self):
        cod = """
con = P.conectar()
con.execute("INSERT INTO produtos(nome, ean, estoque, ativo) VALUES('PRODUTO FICTICIO','7890000000011',5,1)")
con.commit()
r = P.resumo(con)
print(r["modo"] if "modo" in r else "sem-modo-no-resumo-interno", "|", "meta" in r)
print(P.listar(con)["total"])
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(rc, 0, err)

    def test_arquivado_some_da_lista_e_aparece_no_filtro_proprio(self):
        cod = """
con = P.conectar()
con.execute("INSERT INTO produtos(nome, ean, estoque, ativo, arquivado) VALUES('VELHO','7890000000028',0,1,1)")
con.execute("INSERT INTO produtos(nome, ean, estoque, ativo) VALUES('NOVO','7890000000035',3,1)")
con.commit()
def nomes(f):
    return sorted(x["nome"] for x in P.listar(con, "", f)["itens"])
print(nomes("todos"), nomes("arquivados"))
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(rc, 0, err)
        self.assertEqual(out, "['NOVO'] ['VELHO']", err)


class ImportacaoIfood(unittest.TestCase):
    COD = """
import json
con = P.conectar()
con.execute("INSERT INTO produtos(nome, ean, estoque, ativo) VALUES('ALTACOPPO','7898918330264',20,1)")
cab = ["ean_do_produto","nome_do_produto","preco_integracao","qtd_estoque_integracao","em_venda","dt"]
P.ler_xlsx = lambda raw: LINHAS
%s
"""

    def test_arquivo_so_com_cabecalho_e_recusado_e_nao_apaga_o_catalogo(self):
        cod = self.COD % """
LINHAS = [cab, ["7898918330264","Copo","14.14","20","true","2026-12-14"]]
print(P.importar_ifood_catalogo(con, b"x")["itens"])
LINHAS = [cab]
try:
    P.importar_ifood_catalogo(con, b"x"); print("ACEITOU")
except ValueError as e:
    print("recusou:", "SEM PRODUTOS" in str(e))
print(con.execute("SELECT COUNT(*) FROM ifood_catalogo").fetchone()[0])
print(dict(con.execute("SELECT chave, valor FROM meta WHERE chave='ifood_catalogo_itens'").fetchall())) 
"""
        rc, out, err = rodar(cod, modo="teste")
        linhas = out.splitlines()
        self.assertEqual(linhas[:3], ["1", "recusou: True", "1"], out + err)
        self.assertIn("1 itens", out)

    def test_importar_liga_o_produto_ao_ifood_pelo_codigo_de_barras(self):
        cod = self.COD % """
LINHAS = [cab, ["7898918330264","Copo","14.14","20","true","2026-12-14"]]
P.importar_ifood_catalogo(con, b"x")
print([tuple(r)[:2] for r in con.execute("SELECT canal, status FROM canais")])
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(out, "[('ifood', 'Em venda')]", err)

    def test_duplicado_arquivado_nao_rouba_a_ligacao(self):
        cod = self.COD % """
con.execute("INSERT INTO produtos(nome, ean, estoque, ativo, arquivado) VALUES('VELHO','7898918330264',0,1,1)")
LINHAS = [cab, ["7898918330264","Copo","14.14","20","true","2026-12-14"]]
P.importar_ifood_catalogo(con, b"x")
print([r["nome"] for r in con.execute("SELECT p.nome FROM canais c JOIN produtos p ON p.id=c.produto_id")])
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(out, "['ALTACOPPO']", err)


class Login(unittest.TestCase):
    def test_senha_certa_entra_errada_nao_e_limite_de_tentativas(self):
        cod = """
import json
cfg = json.load(open(P.CONFIG_PATH)); cfg["senha_hash"] = P.gerar_hash("senha-ficticia-de-teste")
json.dump(cfg, open(P.CONFIG_PATH, "w"))
con = P.conectar()
print("entrou" if P.tentar_login(con, "1.1.1.1", "senha-ficticia-de-teste") else "?")
res = []
for i in range(7):
    try:
        P.tentar_login(con, "2.2.2.2", "errada"); res.append("entrou")
    except PermissionError as e:
        res.append(str(e)[:12])
print(res)
try:
    P.tentar_login(con, "2.2.2.2", "senha-ficticia-de-teste"); print("ENTROU_MESMO_BLOQUEADO")
except PermissionError:
    print("bloqueado-pelo-limite")
"""
        rc, out, err = rodar(cod, modo="teste")
        l = out.splitlines()
        self.assertEqual(l[0], "entrou", err)
        self.assertEqual(l[2], "bloqueado-pelo-limite", out + err)
        self.assertIn("Muitas tent", l[1])


if __name__ == "__main__":
    unittest.main()
