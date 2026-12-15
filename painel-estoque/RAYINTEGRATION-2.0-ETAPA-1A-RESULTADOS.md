# RayIntegration 2.0 — Etapa 1A: resultados dos 5 ajustes da auditoria

Status: aguardando aprovação definitiva da Humanize. Nada foi publicado, instalado em cliente nem comunicado com loja real. O `iniciar.bat` do cliente e a instalação atual (versão 20) estão intactos. A visibilidade do repositório existente **não** foi alterada.

Branch: `claude/admiring-euler-upix5g`. Testes: **38 passam** (`cd tests && python3 -m unittest discover -s .`).

## Ajuste 1 — `iniciar-teste.bat`
- `set PAINEL_MODO=teste` é a primeira ação do arquivo e vale mesmo que o Windows já tenha `PAINEL_MODO=real` (o `set` da janela vence a variável do computador).
- Apaga, só para essa janela, todas as chaves possíveis: Nuvemshop, iFood (real e teste), 99Food, senha, backup externo, e as URLs base das APIs. Fixa `PAINEL_HOST=127.0.0.1`.
- Banco e config só em `dados-teste\`. **Parou de copiar o `banco.db` real** (a versão anterior copiava).
- Se a pasta `dados-teste` tiver um banco que não seja fictício, o teste não sobe e avisa.

## Ajuste 2 — só dados fictícios
- Novo `ferramentas/criar_dados_ficticios.py`: cria 40 produtos fictícios ("PRODUTO FICTICIO 01"…), código de barras inventado, `config.json` com `{"ambiente": "ficticio"}` e nenhuma credencial.
- No modo teste, `painel.py` recusa:
  - config sem a marca `"ambiente": "ficticio"` (o `config.json` de produção não tem);
  - banco com produtos e sem a marca de fictício. A checagem abre o arquivo **somente leitura, antes de qualquer escrita**, então o banco recusado não é modificado. (Um teste pegou uma falha da primeira versão, em que a checagem vinha depois de criar tabelas, e foi corrigida.)
  - banco/config que não estejam numa pasta `dados-teste*` ou na pasta temporária; credenciais do ambiente do computador são ignoradas.
- **Atenção na máquina da Jaque:** se existir uma pasta `dados-teste` criada pela versão antiga do `.bat`, ela pode conter uma **cópia do banco real**. A nova versão recusa usá-la. Ela deve ser apagada (o painel real não é afetado).

## Ajuste 3 — indicador do modo
Selo pequeno ao lado do nome da loja: **Real** (verde), **Bloqueado** (âmbar) ou **Teste** (cinza). Com explicação ao passar o mouse. Sem mudar layout, cores ou organização. Conferido em captura de tela no computador e no celular (modo teste, dados fictícios).

## Ajuste 4 — testes da inicialização (`tests/test_inicializacao_teste.py`, 12 testes)
- Conteúdo do `.bat`: modo teste definido antes de iniciar o Python, sem `copy`, só `dados-teste`, só 127.0.0.1, todas as chaves apagadas, `iniciar.bat` sem modo.
- **Simulação sobre ambiente hostil:** o teste aplica exatamente os `set` do `.bat` sobre um ambiente com `PAINEL_MODO=real`, tokens, senha, `PAINEL_HOST=0.0.0.0`, URL real da Nuvemshop e um banco/config de "produção" (fictícios, com sentinela). Resultado: sobe em modo teste, só 127.0.0.1, 40 produtos fictícios, `nuvemshop_configurada=false` e **banco/config de produção byte a byte iguais** (hash SHA-256 antes e depois), inclusive o banco que estava ao lado do painel.
- Recusas: banco antigo copiado (e provado intocado), config com cara de produção (e o valor da chave não aparece na mensagem), caminhos de produção mesmo com marca.
- Indicador presente na tela e `modo` informado pela API.

## Ajuste 5 — arquivos confidenciais no repositório e no histórico
Método: percorri os 139 commits, todas as branches remotas e as 459 versões de arquivo de texto, uma vez cada. Só reporto nomes de arquivo e contagens. Nenhum conteúdo foi exibido.

| Verificação | Resultado |
|---|---|
| Arquivos sensíveis por nome (`config.json`, `*.db`, `*.xlsx`, `*.csv`, `*.zip`, backups, `.env`, chaves) no histórico | **Nenhum.** Só `definir-senha.bat` (script, sem senha) e `static/n99_treino.csv` (tabela de treino de categorias, sem credenciais, é versionada de propósito) |
| Tokens, segredos, senhas ou `Bearer` com valor | **Nenhum**, em nenhum commit |
| Chaves privadas | **Nenhuma** |
| Sequências hexadecimais longas (40–64) e UUID (ids de loja/merchant do iFood) | **Nenhuma** |
| Banco SQLite, planilhas, ZIPs, backups | **Nenhum** no histórico |
| ID da loja Nuvemshop (identificador, não credencial) | 1 arquivo: `painel-estoque/config.exemplo.json` |
| E-mails, telefones, CNPJ | Só em páginas de propostas e no site (`index.html`, `PADRAO-PROPOSTAS.md`, propostas de clientes): dados de contato de divulgação |

O `.gitignore` já protege `config.json`, `banco.db*`, `dados/`, `*.xlsx`, `*.csv`, `fotos/` e `backups/`.

**Riscos que existem, mesmo sem credenciais vazadas:**
1. **O repositório é público** (confirmado pela API) e mistura clientes: o histórico tem `painel-vibepetz/` (100 caminhos), `proposta-vibe-petz`, propostas de outros clientes (Adega Nova Danfer, Chay Holanda, Espaço Granada, Maré Petshop, Ariane) e o painel da Casa de Embalagens. Isso viola a regra de separação entre clientes.
2. Os `.md` do painel descrevem a operação de um cliente (rotinas, fluxos, integrações). Não é credencial, mas é informação comercial.
3. `config.exemplo.json` traz o ID real da loja Nuvemshop (identificador, mas ligável ao cliente).
4. A varredura procura padrões conhecidos. **Não prova** ausência de qualquer segredo em formato incomum. Por precaução, as chaves que já foram coladas em conversas (token Nuvemshop e Client Secret do iFood) devem ser **giradas**, independentemente do repositório.

## Proposta de migração para repositório privado (sem alterar o atual)
Nada abaixo foi executado. Cada passo precisa de autorização.

1. **Criar repositório novo e privado**, por exemplo `rayintegration` (a criação é feita por vocês na conta da Humanize; eu apenas preparo o conteúdo). Um repositório separado por cliente **não** é necessário: o RayIntegration 2.0 será um sistema único multiempresa. Dados de cada cliente ficam fora do Git.
2. **Levar só o código, sem histórico:** exportar um snapshot da pasta `painel-estoque/` (sem `dados-teste`, `banco.db`, `config.json`, `.zip`). Histórico antigo não vai: ele mistura clientes. As etapas 1A+ ficam como commits novos.
3. **Higiene antes do primeiro commit:** trocar o ID real em `config.exemplo.json` por um placeholder; revisar os `.md` e deixar no novo repositório só documentação técnica, movendo relatórios operacionais do cliente para uma pasta fora do Git; conferir o `.gitignore`; varrer o conteúdo com o mesmo script antes de subir (rodando no CI).
4. **Regras do novo repositório:** branch `main` protegida; revisão obrigatória; verificação automática de segredos (`gitleaks` ou equivalente) e a suíte de testes a cada push; sem GitHub Pages; acesso só a quem precisa (princípio do menor privilégio).
5. **Repositório atual:** manter público até a Humanize decidir. Recomendo, em momento posterior e com autorização: (a) tornar privado ou (b) manter só o site institucional. Nesse ponto é preciso tratar o histórico, que expõe os projetos de outros clientes, com autorização de cada um.
6. **Vibe Pet:** ter pasta, repositório e dados totalmente separados (ou, na Etapa 2, uma empresa dentro do sistema multiempresa, nunca uma pasta ao lado).
7. **Giro de chaves:** girar o token da Nuvemshop e o Client Secret do iFood, digitados só pelo cliente no `config.json` local.
8. **Plano de volta:** o repositório novo é aditivo; apagar o novo repositório não afeta o atual nem a instalação do cliente.

## Limitações
- O `.bat` não pôde ser executado no Windows aqui. Validei o conteúdo e simulei os mesmos `set` em Linux sobre um ambiente hostil.
- A decisão de como o `iniciar.bat` do cliente passará a liberar o modo real (`PAINEL_MODO=real`) continua pendente. Enquanto isso, a nova versão fica bloqueada por padrão.
- O selo de modo aparece no topo da tela principal; as telas Conferir e Prioridades não ganharam o selo (para não mexer no visual além do pedido).
