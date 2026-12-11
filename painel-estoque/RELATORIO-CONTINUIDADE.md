# Relatório de continuidade — Casa de Embalagens Cangaíba
Atualizado em 11/12/2026. Para continuar em outra sessão: cole este arquivo no início da conversa.
Nenhuma senha, token ou chave está neste documento (e nunca devem ser pedidos ou escritos no chat).

## 1. Como trabalhar com a dona do projeto
- Responder em português, curto, um passo de cada vez. Ela costuma estar cansada e não é técnica.
- Nunca pedir nem repetir segredos. Credenciais ela digita sozinha no `config.json`.
- Nada é escrito em loja real (iFood, 99Food, Nuvemshop) sem prévia e OK explícito dela.
- Regras de preço: Gestor Z é o oficial; site = Gestor Z; iFood/99 = Gestor Z ÷ 0,70 (tolerância R$ 0,05).
- Não alterar preço, estoque ou código de barras; não apagar/desativar produtos no projeto de catálogo.
- Não contratar serviço pago sem autorização. Este projeto é só da Casa de Embalagens: não usar nem citar informações de outros clientes ou painéis. O relatório do portal iFood Developer serve apenas para entender como o portal funciona.
- 202 do iFood não é prova de publicação.

## 2. O sistema
- Painel local `painel-estoque/` (Python stdlib + SQLite + HTML/JS estático), em `127.0.0.1:8765` no PC dela (Windows); celular via Tailscale.
- Escopo: controle de estoque, integrado a Nuvemshop, iFood (API de Item, homologada, loja real com travas) e 99Food.
- Repositório: `raiana77hits/moara.landing.pages`, branch `claude/admiring-euler-upix5g` (tudo commitado e enviado). Entregas em zip cumulativos; último: v9.63 (programa versão 16).
- Testes usam bancos temporários (variáveis PAINEL_DB, PAINEL_CONFIG, PAINEL_PORTA) e Playwright.

## 3. O que já foi feito
**iFood**
- Envio real pela API com travas: 1º envio de 1 item, digitar ENVIAR, backup JSON em `backups/`, limite de 100 por lote.
- Modos: atualizar, post, reset (só teste), desativar (estoque 0 + inativo), preço.
- "Zerar e desativar não contados" (lista + modo). Ela desativou cerca de 300 itens e a lista chegou a 0.
- 429 (limite) em lote de 100: nada foi aplicado; orientamos lotes menores.
- Histórico "iFood (loja real)" registra cada envio.

**99Food**
- API só em prévia (envio travado: `N99_ENVIO_LIBERADO=False`). Rotas `/api/n99-api/...`.
- Planilha "Editar itens em lote" gerada pelo painel para subir no portal, usando o modelo `99food_editar_7.xlsx` (primeira coluna "ID do item*", 14 colunas, dados da linha 3). Opção "zerar tudo que não foi contado". Máx. 3000 por planilha.
- O portal da 99 aplica só o estoque e **ignora a coluna Disponibilidade**.
- App de teste e estabelecimento de teste criados no portal da 99 (ela fez). Chaves em `config.json`: `n99_teste_app_id`, `n99_teste_app_secret`, `n99_teste_app_shop_id`.

**Painel**
- Tela inicial "Lojas online" acompanha catálogos importados e envios pela API, com data "lido em".
- Estoque contado: usa a estimativa, exceto se zerar quando a contagem é maior que 0.

**Catálogo iFood profissional (diagnóstico, nada implementado)**
- `painel-estoque/DIAGNOSTICO-CATALOGO-IFOOD.md` (seções 1–12). Exportação de 27/11 (2.787 itens): 51% sem descrição, 38% sem foto, 31% sem marca, 29% nomes em maiúsculas, 10% com abreviação, 29 códigos fora do padrão.

**99Food — catálogo novo do zero (v9.61, 11/12)**
- Ela apagou o catálogo antigo no portal da 99 e criou **29 categorias novas** (lista fixa em `CATEGORIAS_99`, no `painel.py`). O nome tem de ser idêntico ao do portal.
- `static/n99_categorias_map.json` reescrito: 34 nomes antigos → as 29 novas. Nomes genéricos das 14 categorias intermediárias (ex.: "Cozinha e Mesa", "Embalagens") **não** foram mapeados de propósito: caem na lista de conferir em vez de ir para a categoria errada.
- Trava `_cat99_nova`: categoria fora das 29 vira vazio e o produto sai marcado para revisão.
- Nova seção na aba 99 do diálogo "Planilhas dos apps": **Montar o catálogo da 99 do zero**. Mostra quantos produtos estão prontos, quantos vieram com a categoria do catálogo antigo, quantos foram deduzidos pelo nome e quantos ficaram sem categoria.
- Três rotas novas: `/api/n99/novo/previa`, `/api/n99/novo.xlsx` (`teste=1` gera só 5 itens) e `/api/n99/novo-revisar.csv` (lista do que precisa conferir).
- Só entram produtos **contados** (`conferido_em` preenchido), com código de barras válido e preço; preço = Gestor Z ÷ 0,70.
- `importar_n99_catalogo` agora grava `backups/n99_classificacao_AAAAMMDD_HHMMSS.csv` **antes** do `DELETE FROM n99_catalogo`, para não perder a classificação dos 2.744 produtos. Mesmo assim: **não importar catálogo vazio da 99 no painel**.
- `static/n99_treino.csv` adaptado às 29 categorias: os 14 rótulos antigos eram mais grossos (ex.: "Cozinha e Mesa" virou cinco categorias), então o rótulo antigo passou a servir de contexto e regras de palavra-chave escolhem a categoria nova dentro dele. Aproveitados **2.286 de 2.744** exemplos (antes só ~277 sobreviviam ao filtro), com exemplos em todas as 29. Script que fez a conversão: `ferramentas/remapear_treino_99.py` (refaça por lá se as categorias da 99 mudarem).
- Teste da dedução por nome com catálogo vazio: 19 de 20 produtos inventados foram para a categoria certa; o único erro saiu com confiança "média", ou seja, cai na lista de conferir em vez de ir errado.
- **v9.62 (11/12, depois do teste real):** o teste de 5 itens no portal mostrou 4 produtos com categoria em branco e 1 errado ("A vence maridão multiuso" como Papel Higiênico). Causa: a lista de treino antiga. Correções: (a) categoria é obrigatória na 99, então item sem categoria **não entra mais na planilha** — vai só para a lista de conferir, marcado "FORA DA PLANILHA - escreva a categoria"; (b) a planilha de teste passou a trazer 5 produtos de **categorias diferentes**, em vez dos 5 primeiros em ordem alfabética; (c) a tela mostra quantos entram na planilha, não o total contado. Programa versão 15, tela 9.16.
- **v9.63 (11/12, 2º teste real):** o 2º teste veio com as 5 categorias preenchidas, mas 2 erradas ("Abafador de hambúrguer" como Sacos e Sacolas, "Abridor de coco" como Lavanderia — o "coco" casou com "sabão de coco"). O palpite por parecença não basta. Novidades: (a) `_REGRAS_99`, tabela de palavras-chave que decide a categoria **antes** do palpite (ex.: VASSOURA, MARMITEX, ABRACADEIRA, INSETICIDA); (b) palavras que servem para dois mundos (PRATO, COPO, POTE, BANDEJA, FORMA...) contam só como palpite, nunca como certeza, e a parecença tem preferência sobre elas; (c) `_cat99_nova` passou a comparar **sem acento e sem pontuação** — antes "Utensilios" não achava "Utensílios" e o painel teria escrito nomes de categoria que a 99 não tem. Medição contra os 2.744 produtos do catálogo antigo: a regra decide 52% deles, e 86,3% desses batem com a classificação antiga (o resto é quase todo caso em que a regra está mais certa, como lixeira e bacia). Teste com 20 produtos reais: 20 acertos. Programa versão 16, tela 9.17.
- Se faltar o modelo `.xlsx` em `static/modelos/`, o painel agora diz qual arquivo falta e onde baixar, em vez de dar erro técnico. Lembrete: `static/modelos/*.xlsx` existe só no PC dela (é gitignorado) — não procurar no repositório.
- Testado aqui com banco temporário: prévia 200, CSV de conferência 200, planilha com preço ÷ 0,70 correto, categorias mapeadas, produto desconhecido indo para conferência. A geração do `.xlsx` em si não pôde ser testada no container (falta o modelo).

## 4. Achados importantes (relatório do portal iFood Developer, 4/12)
- `details.imageUrl` e `details.description` existem, sem regras de formato, tamanho ou HTTPS.
- Não há endpoint de status. O suporte (ticket 36555112) oferece validar o envio por chamado.
- Não está documentado que o iFood ignore foto/descrição de item que já existe no catálogo global (continua suposição).
- POST = envio completo (omitido volta ao padrão, null apaga). PATCH altera só o enviado.
- Limites: 25% do catálogo por 30–35 min; carga completa (reset) 1x/dia; item inativo/preço zero sem atualização por 15 dias é removido.
- **Risco no nosso código:** `ifood_item_corpo` (painel.py ~linha 747) manda `details` em todo POST: `description` = nome, `imageUrl` só se a Nuvemshop tiver foto. Pode sobrescrever/apagar foto e descrição já existentes no iFood. Compatível com "Detalhes do Produto foi alterado para ''" no histórico (não confirmado).

**Painel — versões recentes (dez/2026)**
- v9.52: `details` (foto/descrição) só vai no iFood em item novo (POST); item existente só preço/estoque/ativo.
- v9.53: lista "Contados com estoque e NÃO vendendo no iFood" e botões do diálogo iFood agrupados.
- v9.54: botão único "Nuvemshop (API)" reúne ler loja, estoque, cadastrar, fotos, categorias, publicar e **ocultar**. Ocultar = esconde no site (`published=false`) o que está publicado e não foi contado: prévia, lote máx. 200, digitar OCULTAR, backup em `backups/ocultar_*.csv` antes de mexer, desfazer pelo backup, histórico "ocultado no site". Roda em segundo plano dentro do painel (uma tarefa por vez; painel precisa ficar aberto).
- v9.55: Ferramentas = Nuvemshop (API), iFood (API), 99Food (API) e "Cruzamento, notas e planilhas" (cruzamento de preços, notas e vendas, planilhas iFood/99); o resto igual.
- v9.56: a tela Ocultar mostra erro em vez de ficar em branco (ela abriu vazia na máquina dela; causa ainda não confirmada).

**Pendências atuais (07/12)**
1. Testar Ocultar com 2–3 produtos, depois em lotes até zerar; depois Publicar só os contados (com foto, preço e estoque > 0).
2. iFood: teste com 3 produtos (fotos frente/verso, código legível, nomes/descrições só com fatos); 240 itens com estoque+preço que não vendem (206 com EAN válido); chamado ao iFood (foto, descrição, normalização); 724 contados × 558 em venda; portal 558 × exportação 689; reexportar catálogo.
3. 99Food: subir `99_TESTE_5_itens_v2.xlsx` e `99_COMPLETA_v2.xlsx`; ~1.100 de 2.744 com estoque aplicado; mensagem ao suporte; 3 chaves de teste; API travada.
4. Dados: preço das duas Coala 260 ml (R$ 26,90 × R$ 30,50, decisão dela); EAN suspeitos (Coala 120 ml, Hillo); 438 sem código real; cruzamento de preços do Gestor Z.
5. Catálogo profissional em fases (nomes, descrições, fotos, piloto).
6. Só ela: rotacionar token Nuvemshop e Client Secret iFood; leitor por câmera.

**Painel — versões 9.57 a 9.60 (08 a 11/12)**
- v9.57/9.58: categorias da planilha da 99 reduzidas para 14 (mapa em `static/n99_categorias_map.json`, exemplos em `static/n99_treino.csv`); classificação mais rápida.
- v9.59: textos mais claros (conectar Nuvemshop, avisos, nomes de botões).
- v9.60: "Trocar as fotos antigas do site pelas novas" (prévia antiga × nova, só a foto principal, antiga guardada em `backups/fotos_antigas`, máx. 30, desfazer; tabela `fotos_nuvem` guarda a data da foto enviada) e campo **Descrição do produto** (painel; Nuvemshop via "Salvar e enviar ao site"; iFood só em produto novo).
- Cópia de teste: `iniciar-teste.bat` (porta 8766, banco `dados-teste`, sem chaves) e `PROMPT-TESTE-NAVEGACAO.md`.

**99Food API (11/12):** qualificação aprovada; apps de teste `BR_T_CasaEmbalagens` e `BR_T_CasaEmbalagens2` criados; o App Secret não aparece em nenhum; chamado aberto no Suporte da 99 (aguardando). Falta: Secret, estabelecimento de teste (Ambiente sandbox) e os 3 dados no `config.json`. Envio continua travado no código.

**iFood — achados de 08/12:** funil 2.803 recebidos → 586 integrados (maior perda entre liberados e integrados); exportação de 03/12: 307 itens ativos com estoque 1000, 44 com código interno, 51 com EAN de 14 dígitos, 9 pares de nomes iguais; planilha de revisão `ifood_revisar_duplicados_e_padrao.xlsx`. Ideia aprovada em conceito, não construída: **vínculos** de produto similar (sugestão por nome/preço/estoque, "É o mesmo / Não é"); precisa da exportação nova para ver qual código o iFood usa.

**EM ESPERA (08/12): melhorias do painel vindas do teste de navegação.** Lembrar a dona de retomar. Ordem sugerida: (1) uma escolha só de real/teste no iFood, com cor fixa; (2) trocar alert/confirm por avisos dentro do painel; (3) etiquetas de loja clicáveis no Conferir + "enviado em dd/mm"; (4) importar a planilha de produtos do cliente; (5) tela única "Sincronizar"; (6) lotes sem limite de 50; (7) novo Início; (8) testar a versão celular (390 px). Textos já corrigidos na v9.59.

## 5. Onde paramos / pendências (histórico de 4/12)
**Aguardando resposta dela**
1. Posso mudar o painel para **não mandar `details` no dia a dia** (só preço, estoque, ativo; PATCH para itens existentes)?
2. Posso começar a fase 1 (área de qualidade + nomes comerciais), sem enviar nada ao iFood?
3. Para os 1.048 itens sem foto: ela tem fotos ou catálogos de fornecedores?
4. Autoriza, no piloto, 1 envio de teste de `details` em 1 produto real?

**Plano em fases (cada uma com aprovação)**
0. Backup e separação de dados entre clientes. 1. Campos novos (nome comercial, descrição, marca, status) e área de qualidade. 2. Nomes comerciais por regra, com planilha de revisão. 3. Descrições só com fatos confirmados. 4. Imagens (1000×1000 JPG fundo branco, hospedagem HTTPS pública, checagem do link). 5. Piloto com 7 produtos reais (PATCH só de `details`, com trava contra preço/estoque/ativo). 6. Atualização em massa em lotes. 7. Estrutura reaproveitável para a Humanize Marketing Digital.
Antes do piloto de imagem/descrição: abrir chamado de validação no iFood (texto sugerido na seção 8 do relatório do portal).

**99Food**
- Confirmar o que o app da 99 mostra para item com estoque 0 e "Disponível" (aparece esgotado?).
- Achar opção de disponibilidade em lote no portal ou esperar liberação da API.
- Estoque aplicado em ~1.100 de 2.744 itens; ver se o resto está pendente. Subir `99_TESTE_5_itens_v2.xlsx` e depois `99_COMPLETA_v2.xlsx`, e baixar o catálogo de novo para conferir.
- Enviar mensagem ao suporte da 99 (planilha não altera disponibilidade).

**iFood**
- Baixar exportação nova (data ≥ 29/11) para conferir as desativações. O portal mostrava 559 em venda contra 1.850 na exportação: reconciliar.
- ~1.300 itens desativados em 28/11 saem do catálogo após 15 dias sem atualização (~13/12). Se quiser reativar algum, fazer antes (lista dos que têm estoque contado).

**Ações só dela**
- Terminar as 3 chaves da 99 em `config.json`.
- Trocar (rotacionar) o token da Nuvemshop e o Client Secret do iFood, que vazaram no chat.
- Leitor de código de barras pela câmera (garrafas brilhantes): ainda sem solução; ideias: leitor Bluetooth, zxing-cpp.

## 6. Ideias opcionais
Lembrete ao meio-dia, botão único "Atualizar estoque nos apps", alertas de divergência, catálogo da 99 por API, validação por OCR.

## 7. Como retomar
Abrir esta sessão (https://claude.ai/code/session_01QqojUfujzTNRhp1bAwsWBV) ou colar este arquivo numa sessão nova, e responder as perguntas da seção 5.
