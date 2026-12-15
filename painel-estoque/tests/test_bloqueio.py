"""Etapa 1A, item 1: o painel não pode falar com loja real fora do modo 'real', nem com credenciais configuradas."""
import json
import os
import subprocess
import sys
import unittest

from _util import (Falso, RAIZ, TOKEN_AMBIENTE, TOKEN_CONFIG, ambiente, cenario, rodar, servidor_falso)

HOSTS_REAIS = ["https://api.tiendanube.com/v1/1/products", "https://merchant-api.ifood.com.br/authentication/v1.0/oauth/token",
               "https://api.99food.com.br/x", "http://203.0.113.9/x"]


class ModoPadrao(unittest.TestCase):
    def test_sem_variavel_o_padrao_e_bloqueado(self):
        rc, out, err = rodar("print(P.MODO)")
        self.assertEqual(out, "bloqueado", err)

    def test_valor_desconhecido_nunca_libera(self):
        for v in ("REAL ", "producao", "1", "true", "Real!"):
            rc, out, err = rodar("print(P.MODO)", modo=v)
            self.assertIn(out, ("bloqueado", "real"), err)
        rc, out, _ = rodar("print(P.MODO)", modo="producao")
        self.assertEqual(out, "bloqueado")
        rc, out, _ = rodar("print(P.MODO)", modo="  REAL ")
        self.assertEqual(out, "real")     # só a palavra 'real' (sem diferenciar maiúscula) libera


class SaidaBloqueada(unittest.TestCase):
    def _todos_bloqueiam(self, modo):
        cod = f"""
import urllib.request
for u in {HOSTS_REAIS!r}:
    try:
        P.abrir_url(urllib.request.Request(u), timeout=3)
        print("VAZOU", u)
    except P.BloqueioExterno:
        print("bloqueado")
"""
        rc, out, err = rodar(cod, modo=modo)
        self.assertEqual(out.split(), ["bloqueado"] * len(HOSTS_REAIS), err)

    def test_bloqueado_com_credenciais_configuradas(self):
        self._todos_bloqueiam("bloqueado")

    def test_teste_com_credenciais_configuradas(self):
        self._todos_bloqueiam("teste")

    def test_padrao_sem_modo(self):
        self._todos_bloqueiam(None)

    def test_urlopen_direto_tambem_e_barrado_pela_trava_do_socket(self):
        """Mesmo código que 'esqueça' abrir_url não consegue sair."""
        cod = f"""
import urllib.request, socket
for u in {HOSTS_REAIS!r}:
    try:
        urllib.request.urlopen(u, timeout=3); print("VAZOU", u)
    except P.BloqueioExterno:
        print("bloqueado")
    except Exception as e:
        print("OUTRO", type(e).__name__)
s = socket.socket()
try:
    s.connect(("203.0.113.9", 80)); print("VAZOU socket")
except P.BloqueioExterno:
    print("bloqueado")
try:
    socket.create_connection(("api.tiendanube.com", 443), timeout=3); print("VAZOU create_connection")
except P.BloqueioExterno:
    print("bloqueado")
"""
        for modo in ("bloqueado", "teste"):
            rc, out, err = rodar(cod, modo=modo)
            self.assertEqual(out.split(), ["bloqueado"] * (len(HOSTS_REAIS) + 2), err)

    def test_funcoes_de_integracao_reais_falham_com_credenciais(self):
        """Chama as funções que de fato falam com Nuvemshop e iFood, com credenciais no config e no ambiente."""
        cod = """
cfg = P.carregar_config()
print("tem_token=", bool(cfg["token"]))
for nome, f in (("nuvem_get", lambda: P._get_nuvemshop(cfg, 1)),
                ("nuvem", lambda: P._nuvem(cfg, "GET", "/products")),
                ("ifood", lambda: P._ifood_http("POST", "/authentication/v1.0/oauth/token", form={"a": "b"})),
                ("baixar", lambda: P._baixar("https://exemplo.com/foto.jpg", "/dev/null"))):
    try:
        f(); print(nome, "VAZOU")
    except P.BloqueioExterno:
        print(nome, "bloqueado")
"""
        for modo in ("bloqueado", "teste"):
            rc, out, err = rodar(cod, modo=modo)
            self.assertIn("tem_token= True", out, err)
            for nome in ("nuvem_get", "nuvem", "ifood", "baixar"):
                self.assertIn(f"{nome} bloqueado", out, f"{modo}: {out} {err}")
            self.assertNotIn("VAZOU", out)

    def test_loja_simulada_local_e_permitida_no_modo_teste(self):
        srv = servidor_falso()
        porta = srv.server_address[1]
        try:
            cod = """
cfg = P.carregar_config()
print(P._get_nuvemshop(cfg, 1))
"""
            rc, out, err = rodar(cod, modo="teste", extra={"NUVEMSHOP_API_BASE": f"http://127.0.0.1:{porta}/v1"})
            self.assertEqual(out, "[]", err)
            self.assertEqual(len(Falso.recebidos), 1)
            cab = Falso.recebidos[0][2]
            # o token usado é o do config de TESTE; o do ambiente do computador foi ignorado de propósito
            self.assertIn(TOKEN_CONFIG, cab.get("Authentication", ""))
            self.assertNotIn(TOKEN_AMBIENTE, cab.get("Authentication", ""))
        finally:
            srv.shutdown()


class RotinasEmSegundoPlano(unittest.TestCase):
    def test_rotina_de_pedidos_nao_roda_fora_do_modo_real(self):
        cod = """
import threading, time
t = threading.Thread(target=P._rotina_pedidos, daemon=True); t.start(); t.join(5)
print("terminou" if not t.is_alive() else "RODANDO")
"""
        for modo in ("bloqueado", "teste"):
            rc, out, err = rodar(cod, modo=modo)
            self.assertEqual(out, "terminou", err)

    def test_servidor_no_modo_teste_nao_liga_pedidos_e_avisa(self):
        srv = servidor_falso()
        p, db, c = cenario()
        env = ambiente(db, c, "teste", {"PAINEL_PORTA": "18977",
                                         "NUVEMSHOP_API_BASE": f"http://127.0.0.1:{srv.server_address[1]}/v1"})
        proc = subprocess.Popen([sys.executable, "-I", "-u", os.path.join(RAIZ, "painel.py"), "servir", "--sem-navegador"],
                                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            import time, urllib.request
            for _ in range(40):
                try:
                    r = json.load(urllib.request.urlopen("http://127.0.0.1:18977/api/resumo", timeout=2))
                    break
                except Exception:
                    time.sleep(0.25)
            else:
                self.fail("servidor de teste não subiu")
            self.assertEqual(r["modo"], "teste")
            self.assertEqual(len(Falso.recebidos), 0, "nenhuma chamada externa pode ter saído")
        finally:
            proc.terminate()
            saida = proc.communicate(timeout=10)[0]
            srv.shutdown()
        self.assertIn("MODO TESTE", saida)
        self.assertIn("DESLIGADA", saida)


class AmbienteDeTeste(unittest.TestCase):
    def test_recusa_banco_ou_config_de_producao(self):
        """No modo teste, o caminho padrão (banco.db/config.json da pasta do painel) é recusado."""
        env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TMPDIR")}
        env["PAINEL_MODO"] = "teste"
        r = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {RAIZ!r}); import painel"],
                           capture_output=True, text=True, env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("MODO TESTE recusado", r.stderr + r.stdout)

    def test_recusa_pasta_que_nao_e_de_teste(self):
        home = os.path.expanduser("~")
        p, db, c = cenario()
        env = ambiente(os.path.join(home, "banco.db"), c, "teste")
        r = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {RAIZ!r}); import painel"],
                           capture_output=True, text=True, env=env)
        self.assertNotEqual(r.returncode, 0)

    def test_credenciais_do_ambiente_sao_ignoradas_no_modo_teste(self):
        cod = """
c = P.carregar_config()
i = P.ifood_config("real")
print("NUVEM_TOKEN=[" + c["token"] + "] LOJA=[" + c["loja"] + "] IFOOD_ID=[" + i["client_id"] + "]")
"""
        rc, out, err = rodar(cod, modo="teste", cfg={})
        self.assertIn("NUVEM_TOKEN=[] LOJA=[] IFOOD_ID=[]", out, err)   # ambiente do computador ignorado
        rc, out, err = rodar(cod, modo="bloqueado", cfg={})
        self.assertIn("id-do-pc", out, err)       # fora do teste o comportamento antigo continua igual


class ModoReal(unittest.TestCase):
    def test_modo_real_so_repassa_a_chamada_e_nao_instala_trava(self):
        """Nada sai de verdade: urlopen é trocado por um substituto antes de tudo."""
        cod = """
import urllib.request, socket
visto = []
urllib.request.urlopen = lambda req, timeout=60: visto.append(req.full_url) or "RESPOSTA_SIMULADA"
r = P.abrir_url(urllib.request.Request("https://api.tiendanube.com/v1/1/products"))
print(r, visto, getattr(socket.socket.connect, "__name__", ""))
"""
        rc, out, err = rodar(cod, modo="real")
        self.assertIn("RESPOSTA_SIMULADA", out, err)
        self.assertIn("api.tiendanube.com", out)
        self.assertIn("connect", out)   # função original do socket, sem a trava
        self.assertNotIn("BLOQ", out)


if __name__ == "__main__":
    unittest.main()
