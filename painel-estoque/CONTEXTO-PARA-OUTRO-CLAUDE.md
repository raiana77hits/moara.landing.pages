# CONTEXTO PARA OUTRO CLAUDE — Painel de Estoque da Casa de Embalagens Cangaíba

> Leia isto INTEIRO antes de qualquer ação. Depois leia `RELATORIO-CONTINUIDADE.md` (histórico por versão) e `DIAGNOSTICO-CATALOGO-IFOOD.md`.
> Atualizado em 11/12/2026 — painel versão **9.60** (UI `VERSAO="13"`, `BUILD="9.14"`).

## 0. Quem é quem e regras de ouro
- **Rai** = dona da Casa de Embalagens Cangaíba. Não é técnica, costuma estar cansada. **Responda em português, curto, UM passo por vez, com instruções explícitas desde o começo de cada tela** (nunca "como já falei" nem "na página que você está").
- **Jaque** trabalha no **iFood**; Rai trabalha na **99Food**; outras sessões do Claude ajudam em paralelo.
- **Segredos**: NUNCA peça nem repita token, App Secret, Client Secret ou senha no chat. Ela digita só no arquivo `config.json` (no PC dela).
- **Nada em loja real** (iFood, 99Food, Nuvemshop) sem **prévia + OK explícito** dela. Não mexa em preço, estoque ou código de barras sem autorização. Não apague/desative itens do catálogo sem decisão dela. Sem serviços pagos.
- **Casa de Embalagens é totalmente separada** de qualquer outro cliente/projeto (ex.: Vibe Pet). "Um painel é um painel, outro painel é outro painel." Nunca cite dados de outro cliente.
- Faça **backup antes de mudar** algo. Pergunta de aprovação: termine com a pergunta em parágrafo próprio.

## 1. O que é o painel
Um programa local (Python, só biblioteca padrão + SQLite + HTML/JS estático) que roda no PC Windows da Rai em `http://127.0.0.1:8765` (pasta `C:\Users\bruno\Downloads\painel-estoque-v6\painel-estoque`). Pelo celular, via Tailscale. Serve para ser o **cadastro central** de produtos: estoque contado à mão, preços, fotos, descrições, categorias — e a partir dele alimentar **Nuvemshop (site)**, **iFood** e **99Food**.

Objetivo final: integrar o painel 100% com os apps de delivery, colocar à venda o MÁXIMO de produtos **contados manualmente**, com fotos, descrições e nomes padronizados.

**Regra de preços:** Gestor Z (ERP) é o oficial. Site = preço Gestor Z. iFood e 99 = Gestor Z ÷ 0,70 (tolerância R$ 0,05). **Só sobe para os apps o que foi contado manualmente** (conferido).

## 2. IMPORTANTE: onde as coisas estão (a sua sessão NÃO vê o PC da Rai)
O repositório (`raiana77hits/moara.landing.pages`, pasta `painel-estoque/`, branch `claude/admiring-euler-upix5g`) tem só o **código**. Está **só no PC dela** (ignorado pelo git): `banco.db` (dados reais), `config.json` (chaves), `fotos/`, `backups/`, `dados/`, `dados-teste/`, e **`static/modelos/*.xlsx`** (modelos de planilha da 99; `*.xlsx` é gitignorado). Por isso **não existe pasta `static/modelos` no repositório** — não procure; existe só no PC dela. Você trabalha em **cópia do código + bancos de teste temporários**; o que ela precisa rodar chega por **zip** (SendUserFile) ou commit.

## 3. Arquivos
```
painel-estoque/
  painel.py            (~5.255 linhas) servidor + toda a lógica (ThreadingHTTPServer, stdlib)
  static/index.html    (~2.093 linhas) tela principal (abas, diálogos); VERSAO="13", BUILD="9.14"
  static/conferir.html tela de contagem (câmera/código de barras)
  static/prioridades.html, login.html, vendor/
  static/n99_categorias_map.json  (30 categorias antigas da 99 → 14 novas)
  static/n99_treino.csv           (2.744 exemplos nome→categoria; exceção no .gitignore)
  iniciar.bat (porta 8765) | iniciar-teste.bat (porta 8766, cópia de teste, sem chaves)
  iniciar-com-windows.bat, conectar-celular.bat, definir-senha.bat, config.exemplo.json
  LEIA-ME.md, RELATORIO-CONTINUIDADE.md, DIAGNOSTICO-CATALOGO-IFOOD.md, PROMPT-TESTE-NAVEGACAO.md
```
Variáveis de ambiente: `PAINEL_DB`, `PAINEL_CONFIG`, `PAINEL_PORTA`, `PAINEL_HOST`, `PAINEL_SENHA`. Chaves do `config.json`: `nuvemshop_loja`, `nuvemshop_token`, `nuvemshop_user_agent`, `senha`/`senha_hash`, `pasta_backup_extra`, chaves do iFood, e `n99_teste_app_id/app_secret/app_shop_id` (e `n99_real_*`).
Cabeçalho do `painel.py`: "NÃO altera Nuvemshop/iFood/99/Gestor Z, exceto por ações explícitas".

## 4. Banco (SQLite) — tabelas principais
`produtos` (id, sku, gz_codigo, ean, ean_norm, nome, grupo, unidade, custo, preco, preco_gz, estoque, estimado, conferido_em, foto_url, categoria_id/nome, ifood_depto/ifood_cat, **descricao**, obs…) · `canais` (produto_id, canal, id_variacao, id_externo, nome, preco, estoque, status, vendendo) · `historico` · `meta` · `fotos` · `fotos_nuvem` (produto_id, enviada_em, arquivo_mtime) · `importacoes` · `vendas_gz` · `notas_itens` · `de_para` · `ifood_catalogo` · `n99_catalogo` · `pedidos_site`/`pedidos_itens` · `categorias_site` · `categoria_map` · `leituras_sem_cadastro`.
Migrações automáticas em `conectar()` (SCHEMA + ALTER TABLE de colunas faltantes).
**"Contado"** = produto com `conferido_em` preenchido (contagem manual).

## 5. Padrões de código
- Ações que mudam loja externa seguem: `previa_*` (só mostra) → `aplicar_*` (exige confirmação) → `desfazer_*`, com **backup CSV em `backups/` gravado ANTES** e registro no `historico`. Rodam em `_tarefa()` (1 por vez; a tela consulta `/api/tarefa`).
- Nuvemshop: `_nuvem(cfg, método, caminho, corpo)`, `sync_nuvemshop`; publicar/ocultar = `PUT /products/{id} {"published": ...}`; fotos via `/products/{id}/images`.
- iFood (Item API): POST = envio completo (`details` só em item NOVO), PATCH = parcial; resposta **202 é assíncrona, NÃO é "publicado"** (não há endpoint de status); 429 = limite; loja real tem travas (1º envio = 1 item, tipo ENVIAR, backup JSON, limite 100/lote). Há dois seletores (loja de teste × real) — risco conhecido.
- 99Food: o painel gera planilha "Editar itens em lote" (xlsx, a partir de `static/modelos/*.xlsx` no PC dela); o portal ignora a coluna Disponibilidade; **envio por API TRAVADO** (`N99_ENVIO_LIBERADO=False`).
- Testes: bancos temporários + Playwright via node (`NODE_PATH=$(npm root -g) node /tmp/t.js`); o python não tem playwright.

## 6. O que foi construído (v9.52 → v9.60)
- **9.52** iFood: item existente vai por PATCH sem `details`; `details` só em item novo.
- **9.53–9.55** Tela do iFood em 3 passos; listas "contados com estoque e não vendendo"; botões separados por canal (API × planilhas); grupo "Cruzamento, notas e planilhas".
- **9.54/9.56** Nuvemshop: tela única (Ler loja, Estoque, Cadastrar, Fotos sem foto, Organizar categorias, **Mostrar no site o que já contei**, **Esconder do site o que ainda não contei** — máx. 200, backup antes, desfazer, confirma digitando OCULTAR).
- **9.57/9.58** 99Food: categorias reduzidas a **14** (Marmitas e Marmitex, Limpeza e Lavanderia, Cozinha e Mesa, Casa e Utilidades, Embalagens, Descartáveis, Papel Higiênico Toalhas e Guardanapos, Papelaria, Mercearia e Doces, Festas, Higiene e Cuidado Pessoal, Brinquedos, Eletrônicos e Pilhas, Materiais de construção) + classificador por nome em cache. Fraqueza conhecida: "Prego Polido" cai em Cozinha e Mesa.
- **9.59** Textos/botões mais claros ("Colocar à venda no iFood o que já contei", "Tirar do iFood o que ainda não contei"…).
- **9.60** **Trocar fotos antigas do site pelas novas** (máx. 30; baixa a foto antiga para `backups/fotos_antigas/` antes; nova na posição 1; apaga só a antiga principal; desfazer reenvia a antiga) e **campo Descrição** do produto (≤2000 chars; vai ao site como `<p>`; ao iFood só em item novo, ≤800 chars).

## 7. Situação por canal (11/12/2026)
- **Nuvemshop**: conectada (token em `config.json`). Falta: testar Ocultar com 2–3 produtos, depois em lotes; publicar só contados (com foto, preço e estoque>0); testar troca de foto com 1 produto; preencher descrições. Token vazado antes → precisa rotacionar.
- **iFood** (loja real, **Jaque está nele**): funil 2.803 itens → 586 integrados; 307 itens com estoque 1000 (placeholder); 44 códigos internos; 51 EAN-14; 9 pares de mesmo nome; marmitas duplicadas; 329 itens placeholder; 240 itens travados (não vendendo) — falta motivo ("Para cadastrar/Em análise") no Portal; divergência "em venda" 724/689/680/558. Pendente: função de **vínculos** para produtos similares com EAN diferente (ex.: Cabo Tipo C — SM00201096227 × 21321321), teste com 3 produtos (nomes/EAN + fotos frente/verso). Rotacionar Client Secret vazado.
- **99Food** (**Rai está nela**): painel gera planilhas; só libera "Editar"/"Novos" depois de subir o catálogo da 99 ("Baixar dados de todos os itens") no passo 1. API: apps de teste `BR_T_CasaEmbalagens` e `BR_T_CasaEmbalagens2` aprovados, mas **App Secret não aparece** → chamado aberto com o suporte; falta criar loja sandbox (`app_shop_id`) e preencher 3 chaves no `config.json`. Planilhas prontas: `99_TESTE_5_itens_v2.xlsx` e `99_COMPLETA_v2.xlsx`.
- **Dados**: Coala 260ml (R$ 26,90 × 30,50 — decisão dela); EANs suspeitos (Coala 120ml 7894477502104, Hillo 789644421111); 438 produtos sem código de barras válido; leitor de câmera com problema.
- **Em espera** (lembrar a Rai depois): unificar seletor iFood real/teste (prioridade 1), trocar alert/confirm por avisos na tela, rótulos clicáveis de status + "enviado em dd/mm", importar planilha do cliente, tela única "Sincronizar", remover limite de 50/lote, nova tela Início, teste mobile 390px.

## 8. COORDENAÇÃO ENTRE SESSÕES (evita estragar o trabalho)
1. **Só uma sessão por vez edita `painel.py` e `static/index.html`** (arquivos enormes; edições paralelas geram conflito). Sugestão: sessão do iFood e sessão da 99 trabalham em **branches separadas** (`claude/ifood-...`, `claude/99-...`) e a integração/merge é feita por uma só.
2. **Número de versão**: antes de criar, veja o último commit/`RELATORIO-CONTINUIDADE.md`. A próxima livre é **9.61**. Se duas sessões criarem 9.61, renomeie ao mesclar.
3. Registre cada mudança em `RELATORIO-CONTINUIDADE.md` (versão, o quê, por quê) para a outra sessão ler.
4. Não gere zips com o mesmo nome em duas sessões; ponha o nome do canal (ex.: `painel-v9.61-ifood.zip`).
5. Dúvida sobre o estado real do PC/banco da Rai? **Pergunte a ela**; não suponha.

## 9. Vocabulário
Contado/conferido = estoque verificado à mão · Gestor Z = ERP oficial · Item API = API de catálogo do iFood · 202 = aceito, não publicado · Ocultar/Publicar = `published` False/True na Nuvemshop · "Editar itens em lote" = planilha do portal 99.


## ATUALIZAÇÃO: base oficial agora é o programa 17 (tela 11.1)

Esta pasta passou a conter a versão que a Rai realmente usa: layout **RayIntegration** (menu lateral, outra sessão) + 99Food v9.61 (29 categorias) + trabalho da Nuvemshop. **Parta SEMPRE destes arquivos** (ou dos que a Rai instalou); nunca de versões antigas, senão o layout dela some.

Novidades da Nuvemshop (programa 17):
- Preço/estoque no site: `previa_precos_site / aplicar_precos_site / desfazer_precos_site` (rotas `/api/nuvemshop/precos/*`, confirma "PRECO", backup `precosite_*.csv`). Estoque enviado = ESTIMADO de hoje, nunca a contagem antiga.
- Janela de um produto (clique na etiqueta Nuvemshop): `previa_item_site / aplicar_item_site` (ativar, ocultar, cadastrar, cadastrar_ativar, foto, preço), executadas numa FILA em segundo plano (`FILA`, `/api/fila`), com avisos (toast) de 3 s.
- Publicar: filtro "todas as contagens juntas" (`dia=todos`). Cadastro: produto contado à mão já é candidato.
- Ocultar: ids da janela renomeados (`ocu-*`) para não colidir com "Organizar categorias".
- Telas em lote usam `avisar()` ao terminar; podem ser fechadas durante a tarefa.
- Regra: gravação em loja real só com prévia + confirmação + backup + desfazer.
