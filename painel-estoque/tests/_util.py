"""Ajudas dos testes. Tudo aqui usa dados FICTÍCIOS em pasta temporária e nunca toca banco, config ou loja reais."""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading

SENHA_FICTICIA = "senha-ficticia-de-teste"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_CONFIG = "ficticio-token-do-config"
TOKEN_AMBIENTE = "TOKEN_FICTICIO_DO_AMBIENTE"
# Credenciais com cara de reais, só para provar que o bloqueio vale MESMO com elas configuradas.
CONFIG_COM_CREDENCIAIS = {
    "nuvemshop_loja": "ficticio-1234567", "nuvemshop_token": TOKEN_CONFIG,
    "ifood_client_id": "ficticio-id", "ifood_client_secret": "ficticio-segredo", "ifood_merchant_id": "ficticio-loja",
    "ifood_teste_client_id": "ficticio-id-t", "ifood_teste_client_secret": "ficticio-segredo-t",
    "n99_app_id": "ficticio-app", "n99_app_secret": "ficticio-segredo-99",
}


def pasta_nova():
    return tempfile.mkdtemp(prefix="dados-teste-")


def cenario(cfg=None):
    """Cria pasta temporária com config fictício e devolve (pasta, caminho_db, caminho_config)."""
    p = pasta_nova()
    c = os.path.join(p, "config.json")
    dados = dict(CONFIG_COM_CREDENCIAIS if cfg is None else cfg)
    dados["ambiente"] = "ficticio"          # sem esta marca o modo teste recusa o config
    with open(c, "w", encoding="utf-8") as f:
        json.dump(dados, f)
    return p, os.path.join(p, "banco.db"), c


def ambiente(db, cfg, modo=None, extra=None):
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "TMPDIR", "LANG")}
    env.update(PAINEL_DB=db, PAINEL_CONFIG=cfg, NUVEMSHOP_ACCESS_TOKEN=TOKEN_AMBIENTE, NUVEMSHOP_STORE_ID="999",
               IFOOD_CLIENT_ID="id-do-pc", IFOOD_CLIENT_SECRET="segredo-do-pc", IFOOD_MERCHANT_ID="loja-do-pc")
    if modo is not None:
        env["PAINEL_MODO"] = modo
    env.update(extra or {})
    return env


def rodar(codigo, modo=None, extra=None, cfg=None, timeout=60):
    """Roda um trecho de Python isolado (-I) importando painel.py. Devolve (código, saída, erro)."""
    p, db, c = cenario(cfg)
    prefixo = f"import sys; sys.path.insert(0, {RAIZ!r}); import painel as P\n"
    r = subprocess.run([sys.executable, "-I", "-c", prefixo + codigo], capture_output=True, text=True,
                       env=ambiente(db, c, modo, extra), timeout=timeout)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


class Falso(http.server.BaseHTTPRequestHandler):
    """Loja SIMULADA em 127.0.0.1: guarda o que recebeu."""
    recebidos = []

    def _resp(self):
        Falso.recebidos.append((self.command, self.path, dict(self.headers)))
        corpo = b"[]"
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)
    do_GET = do_POST = do_PUT = do_PATCH = _resp

    def log_message(self, *a):
        pass


def servidor_falso():
    Falso.recebidos = []
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Falso)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
