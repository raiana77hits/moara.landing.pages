"""Etapa 1A, item 3: a chave que assina o login nunca pode sair por nenhuma resposta, e pode ser renovada."""
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request

from _util import RAIZ, ambiente, cenario, rodar

SENHA = "senha-ficticia-de-teste"
PORTA = 18978
ROTAS_GET = ["/api/resumo", "/api/produtos", "/api/central", "/api/importacoes", "/api/fila", "/api/tarefa",
             "/api/ifood-api/estado", "/api/n99-api/estado", "/api/categorias", "/api/prioridades",
             "/api/conferidos", "/api/venda/regra", "/api/nuvemshop/backups", "/api/n99-api/listas"]


def subir(modo="teste", db=None, cfg=None):
    """Sobe o painel FICTÍCIO com senha. Devolve (processo, caminho_db, caminho_cfg)."""
    p, db0, c = cenario({"senha_hash": None})
    db = db or db0
    cod = f"import sys; sys.path.insert(0, {RAIZ!r}); import painel as P; print(P.gerar_hash({SENHA!r}))"
    h = subprocess.run([sys.executable, "-I", "-c", cod], capture_output=True, text=True,
                       env=ambiente(db, c, modo)).stdout.strip()
    with open(c, "w") as f:
        json.dump({"senha_hash": h, "ambiente": "ficticio"}, f)
    proc = subprocess.Popen([sys.executable, "-I", "-u", os.path.join(RAIZ, "painel.py"), "servir", "--sem-navegador"],
                            env=ambiente(db, c, modo, {"PAINEL_PORTA": str(PORTA)}),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{PORTA}/login", timeout=2)
            return proc, db, c
        except Exception:
            time.sleep(0.25)
    proc.kill()
    raise AssertionError("painel de teste não subiu")


def requisitar(caminho, cookie=None, corpo=None):
    req = urllib.request.Request(f"http://127.0.0.1:{PORTA}{caminho}", data=corpo, method="POST" if corpo is not None else "GET")
    if cookie:
        req.add_header("Cookie", "painel_sessao=" + cookie)
    if corpo is not None:
        req.add_header("Content-Type", "application/json")
    try:
        r = urllib.request.urlopen(req, timeout=10)
        return r.status, r.read(), r.headers
    except urllib.error.HTTPError as e:
        return e.code, e.read(), e.headers


def entrar():
    st, _, h = requisitar("/api/login", corpo=json.dumps({"senha": SENHA}).encode())
    assert st == 200
    return re.search(r"painel_sessao=([^;]+)", h["Set-Cookie"]).group(1)


class ChaveNaoVaza(unittest.TestCase):
    def test_lista_branca_da_meta(self):
        cod = """
con = P.conectar()
P.set_meta(con, "segredo_sessao", "SEGREDO-X"); P.set_meta(con, "token_qualquer", "T"); P.set_meta(con, "senha_x", "S")
P.set_meta(con, "ifood_catalogo_em", "2026-12-15 10:00"); P.set_meta(con, "envio_ifood_em", "2026-12-15")
P.set_meta(con, "chave_secreta", "K"); P.set_meta(con, "qualquer_coisa_nova", "N"); con.commit()
import json; print(json.dumps(P.meta_publica(con), sort_keys=True))
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(json.loads(out), {"envio_ifood_em": "2026-12-15", "ifood_catalogo_em": "2026-12-15 10:00"}, err)

    def test_nenhuma_resposta_da_api_contem_a_chave(self):
        proc, db, _ = subir()
        try:
            cookie = entrar()
            con = sqlite3.connect(db)
            segredo = con.execute("SELECT valor FROM meta WHERE chave='segredo_sessao'").fetchone()[0]
            con.close()
            self.assertEqual(len(segredo), 64)
            vistos = 0
            for rota in ROTAS_GET:
                st, corpo, cab = requisitar(rota, cookie)
                if st == 200:
                    vistos += 1
                self.assertNotIn(segredo.encode(), corpo, f"{rota} devolveu a chave de sessão")
                self.assertNotIn(b"segredo_sessao", corpo, f"{rota} citou o nome da chave")
                self.assertNotIn(segredo, str(dict(cab)))
            self.assertGreaterEqual(vistos, 8)     # o teste precisa ter olhado respostas de verdade
            # o cookie é só 'expira.assinatura': a chave em si não aparece nele
            self.assertNotIn(segredo, cookie)
        finally:
            proc.terminate()
            proc.communicate(timeout=10)


class Renovacao(unittest.TestCase):
    def test_renovar_derruba_sessoes_antigas(self):
        cod = """
con = P.conectar()
antiga = P.criar_sessao(con)
print("antes", P.sessao_valida(con, antiga))
P.renovar_segredo_sessao(con)
print("depois", P.sessao_valida(con, antiga))
nova = P.criar_sessao(con)
print("nova", P.sessao_valida(con, nova))
print("v", con.execute("SELECT valor FROM meta WHERE chave='segredo_sessao_v'").fetchone()[0])
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(out.split("\n"), ["antes True", "depois False", "nova True", "v 2"], err)

    def test_chave_antiga_e_trocada_uma_unica_vez(self):
        cod = """
con = P.conectar()
antes = P._segredo(con)                 # banco 'antigo': já tem chave, sem marca de versão
print(P.garantir_segredo_renovado(con), P._segredo(con) != antes)
meio = P._segredo(con)
print(P.garantir_segredo_renovado(con), P._segredo(con) == meio)
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(out.split("\n"), ["True True", "False True"], err)

    def test_servidor_no_ar_rejeita_cookie_antigo_depois_da_renovacao(self):
        proc, db, c = subir()
        try:
            cookie = entrar()
            self.assertEqual(requisitar("/api/resumo", cookie)[0], 200)
            r = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "painel.py"), "renovar-sessao"],
                               env=ambiente(db, c, "teste"), capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotEqual(requisitar("/api/resumo", cookie)[0], 200)     # cookie velho caiu
            self.assertEqual(requisitar("/api/resumo", entrar())[0], 200)      # login novo funciona
        finally:
            proc.terminate()
            proc.communicate(timeout=10)

    def test_sem_login_nada_e_servido(self):
        proc, db, _ = subir()
        try:
            self.assertNotEqual(requisitar("/api/resumo")[0], 200)
            self.assertNotEqual(requisitar("/api/resumo", "999999999999.abc")[0], 200)
        finally:
            proc.terminate()
            proc.communicate(timeout=10)


if __name__ == "__main__":
    unittest.main()
