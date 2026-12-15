"""Monta, SOMENTE no computador, uma copia limpa do painel para um repositorio privado.
Nao envia nada para a internet. Uso: python3 ferramentas/preparar_repositorio_privado.py PASTA_DESTINO
Regras: so entram codigo, testes, telas e ferramentas; nenhum relatorio/manual de cliente,
nenhum banco, planilha, configuracao real. No fim varre o resultado procurando segredos."""
import hashlib, os, re, shutil, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERMITIDOS = ["painel.py", "iniciar.bat", "iniciar-teste.bat", "iniciar-com-windows.bat",
              "verificar-ambiente-windows.bat", "definir-senha.bat", "conectar-celular.bat"]
PASTAS = ["static", "tests", "ferramentas"]
SEGREDO = re.compile(r"(access_token|client_secret|app_secret|password|senha)\"?[ \t]*[:=][ \t]*\"(?!ficticio|senha-ficticia|segredo-|real-|token-real|segredo-real||VALOR-SECRETO|0123456789abcdef)[^\"]{12,}\"|Bearer\s+[A-Za-z0-9._-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY", re.I)
PROIBIDO_EXT = (".db", ".sqlite", ".xlsx", ".csv", ".zip", ".bak", ".log")

def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    dest = os.path.abspath(sys.argv[1])
    if os.path.exists(dest) and os.listdir(dest):
        sys.exit("A pasta de destino precisa estar vazia ou nao existir.")
    if dest.startswith(RAIZ + os.sep):
        sys.exit("O destino nao pode ficar dentro do repositorio atual.")
    os.makedirs(dest, exist_ok=True)
    for nome in PERMITIDOS:
        if os.path.exists(os.path.join(RAIZ, nome)):
            shutil.copy2(os.path.join(RAIZ, nome), dest)
    for pasta in PASTAS:
        shutil.copytree(os.path.join(RAIZ, pasta), os.path.join(dest, pasta),
                        ignore=shutil.ignore_patterns("__pycache__", "dados-teste*", "*.pyc"))
    # config de exemplo sem identificador real
    with open(os.path.join(dest, "config.exemplo.json"), "w", encoding="utf-8") as f:
        f.write('{\n  "nuvemshop_loja": "ID_DA_LOJA",\n  "nuvemshop_token": "COLE_AQUI",\n  "ambiente": "ficticio"\n}\n')
    # arquivos de apoio do repositorio novo
    with open(os.path.join(dest, ".gitignore"), "w") as f:
        f.write("banco.db*\nconfig.json\ndados/\ndados-teste*/\nfotos/\nbackups/\nrelatorios-privados/\n*.xlsx\n*.zip\n__pycache__/\n!static/n99_treino.csv\n")
    with open(os.path.join(dest, "README.md"), "w", encoding="utf-8") as f:
        f.write("# RayIntegration (repositorio privado)\n\nSomente codigo. Nunca versionar bancos, planilhas, chaves ou relatorios de clientes.\n"
                "Testes: `cd tests && python3 -W ignore -m unittest discover -s .`\n"
                "Ambiente de teste (Windows): `iniciar-teste.bat` e `verificar-ambiente-windows.bat`.\n")
    os.makedirs(os.path.join(dest, ".github", "workflows"))
    with open(os.path.join(dest, ".github", "workflows", "testes.yml"), "w") as f:
        f.write("name: testes\non: [push, pull_request]\njobs:\n  t:\n    runs-on: ubuntu-latest\n    steps:\n"
                "      - uses: actions/checkout@v4\n      - run: cd tests && python3 -W ignore -m unittest discover -s .\n")
    # varredura
    problemas, manifesto = [], []
    for base, _, arqs in os.walk(dest):
        for a in sorted(arqs):
            p = os.path.join(base, a); rel = os.path.relpath(p, dest)
            if a.lower().endswith(PROIBIDO_EXT) and rel != os.path.join("static", "n99_treino.csv"):
                problemas.append(f"arquivo proibido: {rel}")
            try:
                txt = open(p, encoding="utf-8").read()
                for n, linha in enumerate(txt.splitlines(), 1):
                    if SEGREDO.search(linha):
                        problemas.append(f"possivel segredo em: {rel} linha {n}")
            except Exception:
                pass
            manifesto.append(f"{hashlib.sha256(open(p,'rb').read()).hexdigest()}  {rel}")
    with open(os.path.join(dest, "MANIFESTO.sha256"), "w") as f:
        f.write("\n".join(sorted(manifesto, key=lambda l: l.split('  ',1)[1])) + "\n")
    if problemas:
        print("VARREDURA FALHOU (nomes apenas):"); [print(" -", x) for x in problemas]; sys.exit(1)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=dest, check=True)
    subprocess.run(["git", "add", "-A"], cwd=dest, check=True)
    subprocess.run(["git", "-c", "user.name=RayIntegration", "-c", "user.email=local@invalid",
                    "commit", "-qm", "Copia limpa inicial (somente codigo)"], cwd=dest, check=True)
    print(f"OK: {len(manifesto)} arquivos, varredura sem achados, git local criado SEM remoto em {dest}")

main()
