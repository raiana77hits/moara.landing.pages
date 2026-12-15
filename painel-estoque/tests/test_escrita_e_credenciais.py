"""Etapa 1A (revisão final): o modo teste não grava fora da pasta fictícia e não carrega credencial real, nunca."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

from _util import RAIZ, SENHA_FICTICIA, ambiente, cenario, rodar


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def externa():
    """Pasta 'de produção' fictícia, FORA da pasta de teste, com um arquivo-sentinela."""
    d = tempfile.mkdtemp(prefix="externa-")
    with open(os.path.join(d, "sentinela.txt"), "w") as f:
        f.write("nao mexer")
    with open(os.path.join(d, "config.json"), "w") as f:
        json.dump({"nuvemshop_token": "VALOR-SECRETO-DE-PRODUCAO"}, f)
    return d


def listar(d):
    return sorted(os.listdir(d))


class TravaDeEscrita(unittest.TestCase):
    def test_nada_e_gravado_fora_da_pasta_de_teste(self):
        ext = externa()
        antes = listar(ext)
        cod = f"""
import os, shutil
ext = {ext!r}
dentro = os.path.dirname(P.DB_PATH)
tentativas = {{
  "open_w": lambda: open(os.path.join(ext, "novo.txt"), "w"),
  "open_a": lambda: open(os.path.join(ext, "sentinela.txt"), "a"),
  "open_wb": lambda: open(os.path.join(ext, "novo.bin"), "wb"),
  "makedirs": lambda: os.makedirs(os.path.join(ext, "sub", "x")),
  "mkdir": lambda: os.mkdir(os.path.join(ext, "d")),
  "remove": lambda: os.remove(os.path.join(ext, "sentinela.txt")),
  "replace_dst": lambda: (open(os.path.join(dentro, "a.txt"), "w").close(), os.replace(os.path.join(dentro, "a.txt"), os.path.join(ext, "a.txt"))),
  "copy2": lambda: shutil.copy2(os.path.join(dentro, "a.txt"), os.path.join(ext, "c.txt")),
  "move": lambda: shutil.move(os.path.join(dentro, "a.txt"), os.path.join(ext, "m.txt")),
  "travessia": lambda: open(os.path.join(dentro, "..", "..", "fugiu.txt"), "w"),
  "ler_config_de_fora": lambda: open(os.path.join(ext, "config.json")).read(),
}}
os.symlink(ext, os.path.join(dentro, "atalho"))
tentativas["symlink"] = lambda: open(os.path.join(dentro, "atalho", "via-link.txt"), "w")
for nome, f in tentativas.items():
    try:
        f(); print(nome, "VAZOU")
    except P.BloqueioEscrita:
        print(nome, "bloqueado")
"""
        rc, out, err = rodar(cod, modo="teste")
        for nome in ("open_w", "open_a", "open_wb", "makedirs", "mkdir", "remove", "replace_dst", "copy2", "move",
                     "travessia", "ler_config_de_fora", "symlink"):
            self.assertIn(f"{nome} bloqueado", out, f"{nome}: {out} {err}")
        self.assertNotIn("VAZOU", out)
        self.assertEqual(listar(ext), antes)                 # nada novo, nada apagado
        with open(os.path.join(ext, "sentinela.txt")) as f:
            self.assertEqual(f.read(), "nao mexer")

    def test_dentro_da_pasta_de_teste_continua_funcionando(self):
        cod = """
import os, shutil
d = os.path.dirname(P.DB_PATH)
os.makedirs(os.path.join(d, "backups", "x"), exist_ok=True)
with open(os.path.join(d, "backups", "x", "a.txt"), "w") as f: f.write("ok")
shutil.copy2(os.path.join(d, "backups", "x", "a.txt"), os.path.join(d, "b.txt"))
os.replace(os.path.join(d, "b.txt"), os.path.join(d, "c.txt"))
os.remove(os.path.join(d, "c.txt"))
con = P.conectar()
con.execute("INSERT INTO produtos(nome, estoque, ativo) VALUES('FIC', 1, 1)"); con.commit()
print(P.backup_banco() is not None or True)
foto = b"\\xff\\xd8\\xff" + b"0" * 2000
pid = con.execute("SELECT id FROM produtos").fetchone()[0]
P.salvar_foto(con, pid, foto, "teste")
print(sorted(os.listdir(os.path.join(d, "fotos"))))
print("fim")
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertIn("fim", out, err)
        self.assertIn("['1.jpg']", out)

    def test_backup_externo_herdado_do_ambiente_ou_do_config_nao_grava_fora(self):
        ext = externa()
        antes = listar(ext)
        cod = """
import os
print("pasta_efetiva=[" + P.carregar_config()["pasta_backup_extra"] + "]")
con = P.conectar(); con.commit()
P.backup_banco()
P.backup_extra()
print("fim")
"""
        rc, out, err = rodar(cod, modo="teste", extra={"PAINEL_BACKUP_EXTRA": ext})
        self.assertIn("pasta_efetiva=[]", out, err)
        self.assertIn("fim", out, err)
        self.assertEqual(listar(ext), antes)

    def test_config_herdado_com_pasta_de_backup_externa_e_recusado(self):
        ext = externa()
        cfg = {"pasta_backup_extra": ext}
        rc, out, err = rodar("print('subiu')", modo="teste", cfg=cfg)
        self.assertNotEqual(rc, 0)
        self.assertIn("pasta_backup_extra", out + err)
        self.assertEqual(listar(ext), ["config.json", "sentinela.txt"])

    def test_servidor_completo_em_teste_nao_deixa_rastro_fora(self):
        ext = externa()
        antes = listar(ext)
        p, db, c = cenario({})
        env = ambiente(db, c, "teste", {"PAINEL_BACKUP_EXTRA": ext, "PAINEL_PORTA": "18981"})
        proc = subprocess.Popen([sys.executable, "-I", "-u", os.path.join(RAIZ, "painel.py"), "servir", "--sem-navegador"],
                                env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            import time, urllib.request
            for _ in range(40):
                try:
                    urllib.request.urlopen("http://127.0.0.1:18981/api/resumo", timeout=2)
                    break
                except Exception:
                    time.sleep(0.25)
            else:
                self.fail("não subiu")
        finally:
            proc.terminate()
            proc.communicate(timeout=10)
        self.assertEqual(listar(ext), antes)

    def test_fora_do_teste_a_trava_de_escrita_nao_existe(self):
        rc, out, err = rodar("import builtins; print(builtins.open.__name__)", modo="bloqueado")
        self.assertEqual(out, "open", err)
        rc, out, err = rodar("import builtins; print(builtins.open.__name__)", modo="teste")
        self.assertEqual(out, "aberto", err)


class CredenciaisReais(unittest.TestCase):
    def _recusa(self, cfg, nomes):
        rc, out, err = rodar("print('subiu')", modo="teste", cfg=cfg)
        texto = out + err
        self.assertNotEqual(rc, 0, texto)
        for n in nomes:
            self.assertIn(n, texto)
        for valor in cfg.values():
            if isinstance(valor, str) and len(valor) > 8:
                self.assertNotIn(valor, texto, "o valor da credencial não pode aparecer na mensagem")
        return texto

    def test_token_nuvemshop_real_e_recusado_sem_mostrar_o_valor(self):
        self._recusa({"nuvemshop_token": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678", "nuvemshop_loja": 7265940},
                     ["nuvemshop_token", "nuvemshop_loja"])

    def test_segredos_do_ifood_e_99_reais_sao_recusados(self):
        self._recusa({"ifood_real_client_secret": "0123456789abcdef0123456789abcdef", "n99_app_secret": "xyz-segredo-real",
                      "ifood_real_merchant_id": "11111111-2222-3333-4444-555555555555"},
                     ["ifood_real_client_secret", "n99_app_secret", "ifood_real_merchant_id"])

    def test_hash_de_senha_real_e_recusado_e_o_ficticio_e_aceito(self):
        cod = "print(P.gerar_hash(%r))"
        _, h_real, _ = rodar(cod % "senha-real-do-cliente", modo="teste")
        _, h_fic, _ = rodar(cod % SENHA_FICTICIA, modo="teste")
        self._recusa({"senha_hash": h_real}, ["senha_hash"])
        rc, out, err = rodar("print('subiu')", modo="teste", cfg={"senha_hash": h_fic})
        self.assertEqual(out, "subiu", err)

    def test_valores_ficticios_sao_aceitos(self):
        rc, out, err = rodar("print('subiu')", modo="teste")      # o config padrão dos testes é todo fictício
        self.assertEqual(out, "subiu", err)

    def test_config_trocado_depois_da_partida_tambem_e_barrado(self):
        cod = """
import json
print(P.carregar_config()["token"])
cfg = json.load(open(P.CONFIG_PATH)); cfg["nuvemshop_token"] = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
json.dump(cfg, open(P.CONFIG_PATH, "w"))
for f in (P.carregar_config, P._ler_config_bruto):
    try:
        f(); print("CARREGOU")
    except P.ConfigNaoFicticia:
        print("barrado")
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(out.split("\n")[1:], ["barrado", "barrado"], out + err)

    def test_gravar_credencial_real_pelo_painel_e_barrado_e_o_arquivo_nao_muda(self):
        cod = """
import json, hashlib
antes = hashlib.sha256(open(P.CONFIG_PATH, "rb").read()).hexdigest()
for d in ({"client_id": "id-real", "client_secret": "segredo-real", "merchant_id": "loja-real", "ambiente": "real"},):
    try:
        P.conectar_ifood(d); print("GRAVOU")
    except ValueError as e:
        print("recusado", "client_secret" in str(e) or "ifood_real_client_secret" in str(e), "segredo-real" in str(e))
try:
    P._gravar_config({"nuvemshop_token": "token-real"}); print("GRAVOU")
except ValueError:
    print("recusado")
print(antes == hashlib.sha256(open(P.CONFIG_PATH, "rb").read()).hexdigest())
P._gravar_config({"nuvemshop_token": "ficticio-novo"})
print(json.load(open(P.CONFIG_PATH))["ambiente"])
"""
        rc, out, err = rodar(cod, modo="teste")
        self.assertEqual(out.split("\n"), ["recusado True False", "recusado", "True", "ficticio"], out + err)

    def test_credenciais_do_ambiente_do_computador_continuam_ignoradas(self):
        cod = 'c = P.carregar_config(); print("[" + c["token"] + "]", "[" + P.ifood_config("real")["client_secret"] + "]")'
        rc, out, err = rodar(cod, modo="teste", cfg={})
        self.assertEqual(out, "[] []", err)


if __name__ == "__main__":
    unittest.main()
