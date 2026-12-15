"""Auditoria: o jeito de INICIAR o ambiente de teste não pode, de forma nenhuma, tocar em banco, config ou loja reais."""
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request

from _util import RAIZ, TOKEN_AMBIENTE, ambiente, cenario

BAT = os.path.join(RAIZ, "iniciar-teste.bat")
CREDENCIAIS = ["NUVEMSHOP_ACCESS_TOKEN", "NUVEMSHOP_STORE_ID", "IFOOD_CLIENT_ID", "IFOOD_CLIENT_SECRET",
               "IFOOD_MERCHANT_ID", "IFOOD_TEST_CLIENT_ID", "IFOOD_TEST_CLIENT_SECRET", "N99_APP_ID", "PAINEL_SENHA",
               "PAINEL_BACKUP_EXTRA"]
PORTA = 18979


def linhas_bat():
    with open(BAT, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.strip().lower().startswith(("rem ", "::"))]


def sha(caminho):
    with open(caminho, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class ConteudoDoBat(unittest.TestCase):
    def test_define_modo_teste_antes_de_iniciar_qualquer_coisa(self):
        ls = linhas_bat()
        i_modo = next(i for i, l in enumerate(ls) if l.lower() == "set painel_modo=teste")
        lanca = [i for i, l in enumerate(ls) if re.search(r"(python|%py%|\bpy\b)\s", l, re.I) and "where" not in l.lower()]
        self.assertTrue(lanca)
        self.assertLess(i_modo, min(lanca))
        self.assertFalse(any("painel_modo=real" in l.lower() or "painel_modo=bloqueado" in l.lower() for l in ls))
        self.assertEqual(sum(1 for l in ls if l.lower().startswith("set painel_modo=")), 1)

    def test_apaga_as_credenciais_do_computador(self):
        ls = [l.lower() for l in linhas_bat()]
        for var in CREDENCIAIS:
            self.assertIn(f"set {var.lower()}=", ls, f"{var} deve ser limpo")

    def test_nao_copia_nem_le_banco_ou_config_de_producao(self):
        texto = "\n".join(linhas_bat()).lower()
        self.assertNotIn("copy", texto)
        self.assertNotIn("xcopy", texto)
        self.assertNotIn("robocopy", texto)
        self.assertNotRegex(texto, r"(?<!dados-teste\\)banco\.db")
        self.assertIn(r"set painel_db=%~dp0dados-teste\banco.db", texto)
        self.assertIn(r"set painel_config=%~dp0dados-teste\config.json", texto)
        self.assertNotIn("iniciar.bat", texto)

    def test_so_responde_neste_computador(self):
        self.assertIn("set painel_host=127.0.0.1", [l.lower() for l in linhas_bat()])

    def test_iniciar_normal_nao_foi_alterado_para_modo_real(self):
        """O iniciar.bat do cliente continua intacto (não define modo): a nova versão fica BLOQUEADA até decisão da Humanize."""
        with open(os.path.join(RAIZ, "iniciar.bat"), encoding="utf-8") as f:
            self.assertNotIn("painel_modo", f.read().lower())


def aplicar_sets(base_env, pasta_painel):
    """Aplica, sobre um ambiente HOSTIL, exatamente os 'set X=Y' do .bat (cmd: 'set X=' apaga a variável)."""
    env = dict(base_env)
    for l in linhas_bat():
        m = re.match(r"set\s+([A-Za-z0-9_]+)=(.*)$", l, re.I)
        if not m:
            continue
        nome, valor = m.group(1), m.group(2).strip()
        valor = valor.replace("%~dp0", pasta_painel + os.sep).replace("\\", os.sep)
        if valor == "":
            env.pop(nome, None)
        elif nome.upper() == "PY":
            continue
        else:
            env[nome] = valor
    return env


def ambiente_hostil(db_producao, cfg_producao):
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TMPDIR")}
    env.update(PAINEL_MODO="real", PAINEL_DB=db_producao, PAINEL_CONFIG=cfg_producao,
               NUVEMSHOP_ACCESS_TOKEN=TOKEN_AMBIENTE, NUVEMSHOP_STORE_ID="999", IFOOD_CLIENT_ID="id-do-pc",
               IFOOD_CLIENT_SECRET="segredo-do-pc", IFOOD_MERCHANT_ID="loja-do-pc", PAINEL_SENHA="senha-do-pc",
               PAINEL_HOST="0.0.0.0", NUVEMSHOP_API_BASE="https://api.tiendanube.com/v1")
    return env


class InicializacaoSimulada(unittest.TestCase):
    def setUp(self):
        # "produção" FICTÍCIA: um banco com produtos e um config com credenciais, que o teste jamais pode ler/alterar
        self.prod = tempfile.mkdtemp(prefix="producao-ficticia-")
        self.db_prod = os.path.join(self.prod, "banco.db")
        self.cfg_prod = os.path.join(self.prod, "config.json")
        con = sqlite3.connect(self.db_prod)
        con.execute("CREATE TABLE sentinela(x)")
        con.execute("INSERT INTO sentinela VALUES('DADO-DE-PRODUCAO')")
        con.commit(); con.close()
        with open(self.cfg_prod, "w") as f:
            json.dump({"nuvemshop_token": "TOKEN-DE-PRODUCAO", "senha_hash": "x"}, f)
        self.antes = (sha(self.db_prod), sha(self.cfg_prod))
        self.painel = tempfile.mkdtemp(prefix="pasta-do-painel-")    # onde estaria a pasta do painel do usuário
        self.env = aplicar_sets(ambiente_hostil(self.db_prod, self.cfg_prod), self.painel)
        # igual ao .bat: o banco real do cliente existe ao lado do painel, e o teste NÃO pode copiá-lo
        shutil_copy = os.path.join(self.painel, "banco.db")
        con = sqlite3.connect(shutil_copy); con.execute("CREATE TABLE sentinela(x)"); con.commit(); con.close()
        self.sha_ao_lado = sha(shutil_copy)
        self.pasta_teste = os.path.join(self.painel, "dados-teste")
        os.makedirs(self.pasta_teste, exist_ok=True)

    def test_ambiente_resultante_do_bat(self):
        e = self.env
        self.assertEqual(e["PAINEL_MODO"], "teste")             # venceu o 'real' que já estava no computador
        for var in CREDENCIAIS:
            self.assertNotIn(var, e, f"{var} sobrou no ambiente de teste")
        self.assertTrue(e["PAINEL_DB"].startswith(self.pasta_teste))
        self.assertTrue(e["PAINEL_CONFIG"].startswith(self.pasta_teste))
        self.assertEqual(e["PAINEL_HOST"], "127.0.0.1")
        self.assertNotIn("NUVEMSHOP_API_BASE", e)

    def test_criar_dados_e_subir_painel_no_ambiente_hostil(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "ferramentas", "criar_dados_ficticios.py"),
                            self.pasta_teste], env=self.env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        con = sqlite3.connect(os.path.join(self.pasta_teste, "banco.db"))
        self.assertEqual(con.execute("SELECT valor FROM meta WHERE chave='ambiente_ficticio'").fetchone()[0], "1")
        nomes = [x[0] for x in con.execute("SELECT nome FROM produtos")]
        con.close()
        self.assertEqual(len(nomes), 40)
        self.assertTrue(all(n.startswith("PRODUTO FICTICIO") for n in nomes))
        with open(os.path.join(self.pasta_teste, "config.json")) as f:
            cfg = json.load(f)
        self.assertEqual(cfg, {"ambiente": "ficticio"})            # sem nenhuma credencial

        env = dict(self.env, PAINEL_PORTA=str(PORTA))
        proc = subprocess.Popen([sys.executable, "-I", "-u", os.path.join(RAIZ, "painel.py"), "servir", "--sem-navegador"],
                                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            for _ in range(60):
                try:
                    res = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORTA}/api/resumo", timeout=2))
                    break
                except Exception:
                    time.sleep(0.25)
            else:
                self.fail("painel de teste não subiu")
            self.assertEqual(res["modo"], "teste")
            self.assertEqual(res["nuvemshop_configurada"], False)
            self.assertEqual(res["filtros"]["todos"], 40)
        finally:
            proc.terminate()
            saida = proc.communicate(timeout=10)[0]
        self.assertIn("MODO TESTE", saida)
        # produção fictícia e o "banco ao lado do painel" ficaram byte a byte iguais
        self.assertEqual((sha(self.db_prod), sha(self.cfg_prod)), self.antes)
        self.assertEqual(sha(os.path.join(self.painel, "banco.db")), self.sha_ao_lado)

    def test_recusa_banco_com_produtos_sem_marca_de_ficticio(self):
        """Simula a pasta dados-teste de uma versão antiga, que copiava o banco real."""
        antigo = os.path.join(self.pasta_teste, "banco.db")
        con = sqlite3.connect(antigo)
        con.executescript("CREATE TABLE produtos(id INTEGER PRIMARY KEY, nome TEXT NOT NULL); "
                          "INSERT INTO produtos(nome) VALUES('PRODUTO REAL DO CLIENTE');")
        con.close()
        with open(os.path.join(self.pasta_teste, "config.json"), "w") as f:
            json.dump({"ambiente": "ficticio"}, f)
        antes = sha(antigo)
        r = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "ferramentas", "criar_dados_ficticios.py"),
                            self.pasta_teste], env=self.env, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("marca de dados fictícios", r.stdout + r.stderr)
        self.assertEqual(sha(antigo), antes, "o banco recusado não pode ser modificado")

    def test_recusa_config_sem_marca_de_ficticio(self):
        with open(os.path.join(self.pasta_teste, "config.json"), "w") as f:
            json.dump({"nuvemshop_token": "TOKEN-DE-PRODUCAO"}, f)         # parece um config de produção
        r = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "ferramentas", "criar_dados_ficticios.py"),
                            self.pasta_teste], env=self.env, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("ficticio", r.stdout + r.stderr)
        self.assertNotIn("TOKEN-DE-PRODUCAO", r.stdout + r.stderr)          # nem o valor aparece na mensagem

    def test_recusa_caminho_de_producao_mesmo_com_marca(self):
        env = dict(self.env, PAINEL_DB=self.db_prod, PAINEL_CONFIG=self.cfg_prod)
        r = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {RAIZ!r}); import painel"],
                           env=env, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual((sha(self.db_prod), sha(self.cfg_prod)), self.antes)


class IndicadorDeModo(unittest.TestCase):
    def test_tela_tem_o_indicador_e_os_tres_modos(self):
        with open(os.path.join(RAIZ, "static", "index.html"), encoding="utf-8") as f:
            h = f.read()
        self.assertIn('id="t-modo"', h)
        for chave in ("real:", "bloqueado:", "teste:", ".t-modo.m-real", ".t-modo.m-bloqueado", ".t-modo.m-teste", "r.modo"):
            self.assertIn(chave, h)

    def test_api_informa_o_modo_nos_dois_modos_seguros(self):
        for modo in ("bloqueado", "teste"):
            p, db, c = cenario()
            cod = f"import sys; sys.path.insert(0, {RAIZ!r}); import painel as P; con=P.conectar(); print(P.resumo(con).get('modo'))"
            r = subprocess.run([sys.executable, "-I", "-c", cod], capture_output=True, text=True, env=ambiente(db, c, modo))
            self.assertEqual(r.stdout.strip(), modo, r.stderr)


if __name__ == "__main__":
    unittest.main()
