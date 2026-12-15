# RayIntegration 2.0 — Diagnóstico e proposta da Etapa 1

Status: **somente leitura**. Nenhum arquivo do painel foi alterado, nenhuma API real foi chamada e nenhum dado real foi usado para este diagnóstico. Aguarda autorização expressa da Humanize.

Base analisada: `painel.py` (6.634 linhas, Python padrão + SQLite), `static/index.html`, `conferir.html`, `prioridades.html`, `login.html`.

## 1. Mapa das funcionalidades

| Área | Situação | Classe |
|---|---|---|
| Lista de produtos, filtros, ficha, histórico, busca por EAN | funciona | PRESERVAR |
| Conferência (código de barras, celular, fotos, histórico) | funciona | PRESERVAR (evoluir na Etapa 3) |
| Estoque estimado (contagem + notas − vendas) | funciona, regra espalhada | CORRIGIR (Etapa 3) |
| Prioridades (comprar / mais vendidos) | funciona, uma anomalia aberta | CORRIGIR |
| Arquivar "Não vende mais" | funciona | PRESERVAR |
| iFood: envio por API (preview, confirmação, limite por lote) | funciona | PRESERVAR |
| iFood: importação do catálogo por planilha | funciona, agora recusa arquivo vazio | PRESERVAR |
| iFood: leitura por API | bloqueada pelo iFood (403, falta módulo Merchant) | IMPLEMENTAR (depende do iFood) |
| 99Food: planilhas | funciona | PRESERVAR |
| 99Food: API | bloqueada (falta App Secret) | IMPLEMENTAR (depende da 99) |
| Nuvemshop: leitura, envio, pedidos a cada 10 min | funciona (cliente parado por falta de pagamento) | PRESERVAR |
| Gestor Z: importação de planilhas | importação de planilha "Formato inválido" sem solução | CORRIGIR |
| Login com senha (PBKDF2, sessão assinada) | existe, é uma senha única | CORRIGIR |
| Backups automáticos (`_rotina_backup`) | existe, restauração nunca testada | CORRIGIR |
| Fila de ações | em memória | CORRIGIR (Etapa 4) |
| Multiempresa, usuários, permissões | não existe | IMPLEMENTAR (Etapa 2) |
| Motor de estoque por movimentações, reservas, conciliação | não existe | IMPLEMENTAR (Etapa 3) |
| Botão de emergência, modo teste bloqueado por código | não existe | IMPLEMENTAR (Etapa 1) |
| Suíte de testes | não existe | IMPLEMENTAR (Etapa 1) |

## 2. Auditoria anterior: confirmada ou não no código atual

| # | Problema | Resultado | Evidência |
|---|---|---|---|
| 1 | Sem arquitetura multiempresa | **CONFIRMADO** | um banco, um `config.json`, uma pasta por cliente |
| 2 | Credenciais em arquivo local compartilhável | **CONFIRMADO** | `config.json` guarda tokens e segredos em texto puro; o `.gitignore` o protege do GitHub, mas ele vai dentro dos ZIPs enviados |
| 3 | Chave de sessão devolvida pela API do dashboard | **CONFIRMADO, GRAVE** | `/api/resumo` devolve `SELECT * FROM meta` (painel.py:3140) e a chave `segredo_sessao` fica nessa tabela (painel.py:5397-5402). Quem lê essa resposta consegue forjar cookie de sessão válido. |
| 4 | Sem permissões individuais | **CONFIRMADO** | uma senha única |
| 5 | Peso, volume, unidade e embalagem não gravam | **CONFIRMADO** | a ficha envia `peso_g`, `volume`, `unidade_medida`, `tipo_embalagem` (index.html:1526), mas `peso_g`, `tipo_embalagem` e `unidade_medida` não existem em `painel.py`: o servidor ignora |
| 6 | Quatro colunas ausentes na criação de banco novo | **CONFIRMADO** (decorre do item 5) | mesma busca |
| 7 | Perda do preço local ao atualizar item do iFood | **A TESTAR** | o modo "atualizar" monta corpo leve; precisa teste isolado |
| 8 | Arquivado passa na validação de envio ao iFood | **PARCIAL** | a regra de venda (`regra_venda`) bloqueia arquivado, mas `previa_ifood_item` não consulta `arquivado`: o envio manual não é barrado |
| 9 | Filas em memória | **CONFIRMADO** | `FILA = {...deque...}` (painel.py:2438); reiniciar perde tudo |
| 10 | Regras de preço espalhadas | **CONFIRMADO** | divisor 0,70 aparece em vários pontos |
| 11 | Desconto duplicado PDV x marketplace | **RISCO CONFIRMADO** | venda vem de planilha do PDV (`vendas_gz`) e pedidos do site; hoje iFood/99 não entram, então a duplicação ocorrerá quando entrarem. Precisa de ID único por movimentação. |
| 12 | Pedidos Nuvemshop sem envio automático do estoque | **CONFIRMADO** | `_rotina_pedidos` só chama `sync_pedidos` (lê). Não envia estoque recalculado. |
| 13 | Sem testes automatizados | **CONFIRMADO** | não existe nenhuma pasta ou arquivo de teste |
| 14 | Bibliotecas e arquivos duplicados | **PARCIAL** | `static/vendor` é pequeno; há relatórios `.md` e `.bat` duplicados; verificar o ZIP do cliente |

Outros achados:
- **Limite de tentativas de login:** existe `tentar_login(con, ip, senha)`. Falta testar como limita.
- **Acesso remoto:** por padrão só 127.0.0.1; sem senha, recusa acesso externo (painel.py:5946). Bom. Falta HTTPS (hoje o acesso pelo celular usa Tailscale).
- **Trava de ambiente de teste:** o painel decide "teste" ou "real" pelo ambiente iFood escolhido, mas nada impede tecnicamente uma chamada real se houver credencial no PC.

## 3. Proposta — somente Etapa 1 (segurança, estabilização, backups, versionamento)

### 3.1 O que será feito (em ordem, cada item reversível e aprovado antes do seguinte)

1. **Ambiente de teste blindado (primeiro de tudo).** `PAINEL_MODO=teste` bloqueia no código toda saída para hosts reais (iFood, 99Food, Nuvemshop, Gestor Z): uma função única `chamar_externo()` recusa a chamada, e só aceita um servidor simulado local. Teste automatizado prova o bloqueio mesmo com credencial presente.
2. **Suíte de testes** (`unittest`, só biblioteca padrão) com banco fictício, criada antes de qualquer correção, para fixar o comportamento atual (testes de caracterização).
3. **Vazamento de sessão (item 3).** `/api/resumo` passa a devolver só chaves permitidas da tabela `meta` (lista branca). `segredo_sessao` nunca sai. Em seguida, o segredo é regerado (as sessões abertas caem; todo mundo entra de novo uma vez).
4. **Peso, volume, unidade e embalagem (itens 5 e 6).** Migração que só **adiciona** as 4 colunas (nenhum dado existente é tocado) + gravação correta + teste de ida e volta.
5. **Arquivado no envio (item 8).** A prévia do iFood bloqueia produto arquivado, com aviso claro.
6. **Credenciais fora do ZIP.** Os segredos saem do `config.json` compartilhável para um arquivo de segredos separado (`segredos.json`, fora da pasta distribuída), com permissão restrita. Nunca aparecem em API, tela ou log (teste que varre as respostas procurando valores de segredo). Criptografia em repouso exige biblioteca externa; proponho avaliar na Etapa 2 e, na Etapa 1, só separar e proteger.
7. **Botão de emergência.** Chave "pausar envios" por plataforma, gravada no banco, que toda função de envio consulta antes de sair. Teste: com a pausa ligada, nenhuma chamada sai.
8. **Backups.** Backup automático antes de cada migração e de cada envio em lote; **teste de restauração** automatizado em cópia; backups fora do GitHub (já no `.gitignore`).
9. **Comparação antes/depois.** Ferramenta que gera um resumo (contagem e hash por tabela e por produto) do banco antes e depois de cada migração, e falha se algum dado real mudar.
10. **Versionamento.** Tag Git por versão, `CHANGELOG`, número de versão único (hoje tela e programa são marcados à mão em dois lugares).
11. **Não corrigir ainda (fica para a Etapa 3 ou 4):** fila persistente, regras de preço centralizadas, estoque por movimentação.

### 3.2 Arquivos que serão alterados
`painel.py` (resumo, migração, envio, trava de teste, pausa), `static/index.html` (só o que a ficha já usa; layout intacto), novos: `tests/` e `ferramentas/comparar_bancos.py`. Nenhuma alteração visual além de um indicador "MODO TESTE" e do botão de pausa, que serão apresentados antes.

### 3.3 Riscos
- Trocar o segredo de sessão desloga todos uma vez.
- Mover segredos exige a instalação refeita no PC do cliente: haverá passo a passo e `config.json` antigo continua funcionando até a confirmação.
- A trava de teste não pode atrapalhar a operação real: o modo real continua sendo o padrão no computador do cliente.

### 3.4 Regras de negócio preservadas
Preço Gestor Z oficial; iFood/99 = preço ÷ 0,70 (tolerância R$ 0,05); só produto contado sobe para os apps; iFood 202 ≠ publicado; prévia e confirmação em todo envio; "Não vende mais" mantém desativado.

### 3.5 Testes previstos (todos em dados fictícios)
Trava de modo teste (sem rede); `/api/resumo` sem segredos; varredura de logs e respostas sem credenciais; ida e volta dos 4 campos; migração sem perda (comparação antes/depois); arquivado barrado; pausa de emergência; backup + restauração; login com limite de tentativas; ficha de produto.

### 3.6 Recuperação
Cada etapa em commit próprio + tag; backup do banco antes de cada migração; reversão = voltar a tag e restaurar o backup (procedimento testado em cópia).

### 3.7 Pendências e limitações
- Não existe cópia de nenhum banco real neste ambiente; tudo é testado com banco fictício. A migração em banco real só roda com autorização, em cópia primeiro.
- APIs iFood/99 dependem de liberação deles (Merchant / App Secret).
- Criptografia de credenciais e HTTPS próprio exigem decisão de arquitetura (Etapa 2/5).
- **Vibe Pet:** não tenho acesso nem dados dela; a separação precisa ficar rígida desde já.

## 4. O que preciso da Humanize para começar
1. Aprovar este plano da Etapa 1 (ou ajustar).
2. Dizer se posso começar pelo item 1 (trava de teste) e itens 2 e 3 (testes e vazamento da chave de sessão), que são os mais urgentes.
3. Confirmar que o painel em produção do cliente continua rodando a versão 20 até a Etapa 1 estar testada.
