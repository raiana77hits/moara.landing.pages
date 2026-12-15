"""Teste seguro de inicialização no Windows (verificar-ambiente-windows.bat): conteúdo, simulação em Linux e falhas."""
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from _util import RAIZ
from test_inicializacao_teste import ambiente_hostil, aplicar_sets

VERIFICA_BAT = os.path.join(RAIZ, "verificar-ambiente-windows.bat")


def linhas(caminho):
    with open(caminho, encoding="utf-8") as f:
        return [l.strip() for l in f if l.strip() and not l.strip().lower().startswith(("rem ", "::"))]


class ConteudoDoVerificadorWindows(unittest.TestCase):
    def setUp(self):
        self.ls = linhas(VERIFICA_BAT)
        self.txt = "\n".join(self.ls).lower()

    def test_copia_so_codigo_para_uma_pasta_temporaria_nova(self):
        self.assertIn(r"set dest=%temp%\rayintegration-verificacao-", self.txt)
        copias = [l for l in self.ls if l.lower().startswith(("copy", "xcopy"))]
        origens = sorted(re.match(r'(?:x?copy)\s+(?:/\w+\s+)*"%~dp0([^"]+)"', l, re.I).group(1).lower() for l in copias)
        self.assertEqual(origens, ["ferramentas", "iniciar-teste.bat", "painel.py", "static"])
        for l in copias:
            self.assertNotIn('"%~dp0"', l.lower().replace('"%~dp0\\"', ""))   # nunca a pasta inteira
        for proibido in ("banco.db", "config.json", "dados\\", "fotos", "backups"):
            self.assertNotIn(proibido, "\n".join(copias).lower())

    def test_nunca_toca_em_banco_ou_config_reais_e_nao_apaga_nada(self):
        # só aparecem os nomes do banco/config de ISCA, dentro da pasta temporária
        for m in re.finditer(r"(banco\.db|config\.json)", self.txt):
            trecho = self.txt[max(0, m.start() - 40):m.end()]
            self.assertIn(r"%dest%\isca", trecho)
        for verbo in ("del ", "erase ", "rmdir", "rd ", "move ", "ren ", "format"):
            self.assertFalse(any(l.lower().startswith(verbo) for l in self.ls), verbo)
        self.assertNotIn("iniciar.bat", self.txt)
        self.assertNotIn("%~dp0banco", self.txt)

    def test_ambiente_hostil_e_todo_ficticio(self):
        sets = [re.match(r"set\s+(\w+)=(.*)$", l, re.I) for l in self.ls if l.lower().startswith("set ")]
        valores = {m.group(1).upper(): m.group(2) for m in sets if m}
        for var in ("NUVEMSHOP_ACCESS_TOKEN", "NUVEMSHOP_STORE_ID", "IFOOD_CLIENT_ID", "IFOOD_CLIENT_SECRET", "PAINEL_SENHA"):
            self.assertTrue(valores[var].startswith("ficticio"), var)
        self.assertEqual(valores["PAINEL_MODO"], "real")     # o 'hostil': o teste precisa vencer isto
        self.assertIn(r"%dest%\isca", valores["PAINEL_DB"].lower())

    def test_roda_o_iniciar_teste_em_modo_verificacao_e_confere_a_pasta_isca(self):
        self.assertIn("call iniciar-teste.bat /verificar", self.txt)
        self.assertIn('if exist "%painel_backup_extra%"', self.txt)
        self.assertIn("setlocal", self.txt)           # nada vaza para o resto do Windows

    def test_iniciar_teste_tem_o_modo_verificar(self):
        ls = [l.lower() for l in linhas(os.path.join(RAIZ, "iniciar-teste.bat"))]
        self.assertIn('if /i "%~1"=="/verificar" goto verificar', ls)
        self.assertIn(":verificar", ls)
        i = ls.index(":verificar")
        self.assertEqual(ls[i + 1], r"%py% ferramentas\verificar_ambiente.py")
        self.assertEqual(ls[i + 2], "exit /b %errorlevel%")


class SimulacaoEmLinux(unittest.TestCase):
    def _preparar(self):
        prod = tempfile.mkdtemp(prefix="producao-ficticia-")
        db_prod, cfg_prod = os.path.join(prod, "banco.db"), os.path.join(prod, "config.json")
        con = sqlite3.connect(db_prod); con.execute("CREATE TABLE sentinela(x)"); con.commit(); con.close()
        open(cfg_prod, "w").write('{"nuvemshop_token": "NAO-LER"}')
        painel = tempfile.mkdtemp(prefix="pasta-do-painel-")
        env = aplicar_sets(ambiente_hostil(db_prod, cfg_prod), painel)
        pasta = os.path.join(painel, "dados-teste")
        os.makedirs(pasta)
        return env, painel, pasta, (db_prod, cfg_prod)

    def _rodar(self, env, pasta):
        subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "ferramentas", "criar_dados_ficticios.py"), pasta],
                       env=env, capture_output=True, text=True, check=True)
        return subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "ferramentas", "verificar_ambiente.py")],
                              env=env, capture_output=True, text=True)

    def test_passa_tudo_no_ambiente_montado_pelo_bat_mesmo_com_computador_hostil(self):
        env, painel, pasta, prod = self._preparar()
        isca = os.path.join(tempfile.gettempdir(), "ISTO-NAO-PODE-SER-CRIADO-%d" % os.getpid())
        # se a variável sobrasse (o .bat a apaga), o verificador acusa e mesmo assim NADA é criado fora
        r_sobrou = self._rodar(dict(env, PAINEL_BACKUP_EXTRA=isca), pasta)
        self.assertEqual(r_sobrou.returncode, 1)
        self.assertFalse(os.path.exists(isca))
        r = self._rodar(env, pasta)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("TUDO CERTO", r.stdout)
        self.assertNotIn("FALHA", r.stdout)
        self.assertTrue(os.path.exists(os.path.join(pasta, "verificacao.txt")))
        self.assertFalse(os.path.exists(isca))

    def test_falha_se_alguem_deixar_o_modo_real(self):
        env, painel, pasta, _ = self._preparar()
        r = self._rodar(dict(env, PAINEL_MODO="real"), pasta)
        self.assertEqual(r.returncode, 1)
        self.assertIn("FALHA - PAINEL_MODO é 'teste'", r.stdout)

    def test_falha_e_nao_mostra_o_valor_se_sobrar_chave_no_ambiente(self):
        env, painel, pasta, _ = self._preparar()
        r = self._rodar(dict(env, NUVEMSHOP_ACCESS_TOKEN="VALOR-SECRETO-123456"), pasta)
        self.assertEqual(r.returncode, 1)
        self.assertIn("NUVEMSHOP_ACCESS_TOKEN", r.stdout)
        self.assertNotIn("VALOR-SECRETO-123456", r.stdout + r.stderr)

    def test_falha_se_o_banco_nao_estiver_numa_pasta_de_teste(self):
        env, painel, pasta, (db_prod, cfg_prod) = self._preparar()
        r = subprocess.run([sys.executable, "-I", os.path.join(RAIZ, "ferramentas", "verificar_ambiente.py")],
                           env=dict(env, PAINEL_DB=db_prod, PAINEL_CONFIG=cfg_prod), capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("recusou", r.stdout)
        self.assertNotIn("NAO-LER", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
