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
- Repositório: `raiana77hits/moara.landing.pages`, branch `claude/admiring-euler-upix5g` (tudo commitado e enviado). Entregas em zip cumulativos; último: v9.60 (programa versão 13).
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

## 8. Versão 20a — conectar o painel à API da 99Food (23/12/2026)
Partiu da versão 20 (commit `5e3e8ff`), que é a que a Rai roda. **Não** partiu da 21, de propósito:
a 21 traz o bloqueio técnico de saída para a internet da Etapa 1A, que impediria o teste de conexão.

No diálogo **99Food (API)** entrou a seção **"1. Conectar o painel à API da 99Food"** (a lista rápida virou "2."):
endereço da API, escolha entre aplicativo de teste e real, APPID, App Secret e ID da loja (`app_shop_id`),
com os botões **Salvar e testar** e **Só testar**.

No `painel.py`:
- `n99_base()` lê `n99_base_url` do `config.json` (ou `N99_API_BASE` do ambiente). A 99 não publica esse
  endereço fora do portal dela, por isso ele é um campo e não uma constante.
- `_n99_http()` e `_n99_tentativa()`: GET de leitura, devolvem só código HTTP, `errno` e mensagem. O token
  que a 99 devolve **não** vai para a tela, só um `veio_token` verdadeiro/falso.
- `testar_n99()` chama `/v1/auth/authtoken/get` do jeito que a documentação da 99 manda (app_secret direto);
  se a 99 recusar, tenta de novo assinando com `n99_assinar` e mostra as duas respostas.
- `conectar_n99()` grava as chaves no `config.json` (chmod 600) e já testa. Chaves em branco não apagam as salvas.
- `estado_n99()` agora devolve também o ambiente escolhido, o endereço e os 6 últimos dígitos do APPID e da loja.
  O segredo continua só como ✓ ou —, nunca o valor.

`N99_ENVIO_LIBERADO` continua `False`: isto é só conferência de conexão, não envia nada para o cardápio.

**Falta:** o endereço da API. Precisa ser copiado da documentação dentro do portal da 99 (Plataforma Aberta).
Sem ele o teste responde com um aviso explicando onde achar.

### Endereço da API da 99 e primeiras respostas (23/12/2026)
**Endereço base: `https://openapi.99food.com`** (o portal é `developer-food.99app.com`; são domínios
diferentes, e apontar para o portal devolve a página HTML em vez de JSON). A versão vai no caminho,
ex.: `/v1/auth/authtoken/get`. Teste e produção usam o mesmo endereço, com aplicativos diferentes.
O `.yaml` da documentação está no portal em Common > Integration Guide > API Reference, botão
"Download the YAML zip file". A loja da Casa de Embalagens é **Grocery** (mercado), não Food:
os comandos de item/estoque são os de Grocery, ex. `/v1/item/setStockSync`.

Primeiro teste real, com APPID `…285325`, segredo salvo e `app_shop_id = casa-cangaiba-01`:
- `app_secret` direto → HTTP 200, **código 10101**, "The store authorization information does not exist".
- assinado com `sign` → HTTP 200, **código 10002**, "Parameter error: app_secret cannot be blank".

Leitura: o endereço está certo e a 99 responde. O caminho correto para esse endpoint é o `app_secret`
direto (a tentativa assinada não serve aqui, ela exige o app_secret como parâmetro assim mesmo).
O 10101 é sobre o **vínculo da loja**: `casa-cangaiba-01` ainda não existe do lado da 99. Falta criar o
estabelecimento de teste no portal com esse mesmo texto. O APPID e o segredo passaram pela validação
antes de chegar nessa checagem, o que indica que estão certos (prova definitiva só quando a loja existir).

### Conexão com a API da 99 funcionando (23/12/2026, 15h24)
`Só testar` no painel devolveu **HTTP 200 · código 0 · ok** com `app_secret` direto. Ou seja: APPID,
App Secret e `app_shop_id` aceitos, token da loja obtido. O que destravou foi criar o **estabelecimento
de teste** no portal (Gerenciamento de aplicativo > "Adicionar estabelecimento de teste"), com:
nome "Casa de Embalagens Cangaiba - Teste", AppShopID `casa-cangaiba-01`, tipo de empresa **99Compras**
(mercado, não 99Food), cidade São Paulo, entrega da loja, aceitação de pedidos por **OpenAPI**.
O `app_shop_id` é um apelido que o parceiro escolhe; ele não existe antes de ser criado nesse diálogo.

Sequência completa que funciona, para repetir num aplicativo de produção:
1. Aplicativo criado no portal (o de teste é `BR_T_CasaEmbalagens`, APP ID `…285325`, tipo "Ambiente de teste").
2. Secret visível na tela de detalhes — **com o tradutor do Chrome desligado para o site**, senão a página
   renderiza vazia e o campo não aparece.
3. Estabelecimento de teste criado, com um AppShopID escolhido por nós.
4. No painel: endereço `https://openapi.99food.com`, APPID, segredo e o mesmo AppShopID.

**Próximo passo:** os comandos de item e estoque (lado Grocery, ex. `/v1/item/setStockSync`). Para não
chutar nomes de endpoint, baixar o `.yaml` da documentação do portal: Common > Integration Guide >
API Reference > "Download the YAML zip file". `N99_ENVIO_LIBERADO` continua `False`.

### Comandos da API da 99 (Grocery) — do arquivo oficial, 23/12/2026
Trechos do `99Compras.yaml` oficial (portal > Common > Integration Guide > API Reference >
"Download the YAML zip file") guardados em `painel-estoque/referencia/99-grocery-endpoints.yaml`.
`servers.url` confirma **`https://openapi.99food.com`**.

| O que fazer | Comando |
|---|---|
| Ler o cardápio | `POST /v3/item/item/menu` |
| Preço e disponibilidade | `POST /v3/item/item/updateItems` |
| Estoque | `POST /v1/item/item/setStock` |
| Ver se a tarefa terminou | `GET /v3/item/item/getGroceryMenuTaskInfo` |
| Apagar itens / categorias | `POST /v3/item/item/delItem` · `delCate` |

- O token vai **no corpo JSON, no campo `auth_token`** (não é cabeçalho).
- `updateItems`: item com `app_item_id`, `upc` (código de barras, até 14 dígitos), `item_name` (até 50),
  `price` **inteiro em centavos** e `status` (**1 = disponível, 2 = indisponível**). Opcionais: `short_desc`
  (até 400), `head_img` (URL https da foto), `activity_price`, `item_tags`. É assíncrono: devolve `data.taskID`.
- `setStock`: `stock_list` com `app_item_id` e `stock`. **Só para Grocery.** Limite no arquivo: 1 envio por
  loja a cada 10 minutos. A página web do portal mostra outro nome (`setStockSync`), 1 por minuto, até 2000
  itens. **Divergência entre o arquivo e a página: confirmar com o suporte antes de programar o envio.**
- `status` 1/2 confirma que **a disponibilidade pode ser mudada pela API** — é o caminho para destravar os
  192 itens com estoque que estão "Indisponível".

**Problema achado (23/12):** todo comando da API endereça o item pelo `app_item_id`, e no catálogo baixado
em 16/12 a coluna "ID do item personalizado" está **vazia nos 769 itens** (conferido item a item). As
planilhas que criaram o catálogo não preencheram "ID externo". Então hoje a API não tem como apontar para
um item que já existe, e mandar `updateItems` com o EAN como `app_item_id` provavelmente **criaria itens
novos**, duplicando o catálogo. Antes de qualquer envio: ler o cardápio com `POST /v3/item/item/menu` e ver
o que a 99 devolve como identificador.

### Versão 20c — botão "Ler o cardápio na 99" (23/12/2026)
Leitura pura, para responder como a 99 identifica os itens hoje. `n99_token` pega e guarda o token
(`/v1/auth/authtoken/get`), procurando o campo entre `auth_token`, `access_token`, `accessToken`, `token`,
`authToken`; se não achar nenhum, o erro diz **quais nomes vieram**, sem mostrar valor. `_n99_post` manda o
corpo JSON. `ler_menu_n99` chama `/v3/item/item/menu` com `{"auth_token": ...}` e devolve: código da 99, o
**mapa** das listas (onde, quantos, nomes dos campos), quantos itens e **quantos têm `app_item_id`**, e três
exemplos com os campos de identificação. O token nunca sai do servidor.

Defeito pego no teste e corrigido antes de entregar: `_lista_mais_funda` olhava só a primeira categoria, o
que contaria uma categoria no lugar da loja inteira. Agora junta todas as listas da mesma fundura
(3 itens em 2 categorias passaram a contar 3, não 2). Testado também com `data` nulo, vazio, lista de
números e resposta em HTML: nenhuma derruba o painel.

### Erro 10102 e a tela "Gerenciamento da loja" (24/12/2026)
Em 23/12 às 18h24 UTC o teste deu `código 0 · ok`; às 18h41 e 18h42 do mesmo dia passou a dar
**10102 "The store authorization information has expired"**, nos dois botões (`Só testar` e
`Ler o cardápio`). Logo não é o comando novo: é estado do lado da 99.

O portal, em **Aplicativo > Gerenciamento da loja > Gerenciar estabelecimentos em lote**, mostra uma tabela
com uma linha por estabelecimento de teste e, entre as colunas, **`token`** (o valor em si, em base64) e
**`Expiração do token`**. Há dois estabelecimentos vinculados ao mesmo APPID `…285325`:

| APPshopID | Nome | Expiração do token |
|---|---|---|
| `casa-cangaiba-01` | Casa de Embalagens Cangaiba - Teste | 2026-12-23 10:37:25 UTC |
| `casa-teste-001` | Casa de Embalagens Teste | 2026-11-25 15:58:41 UTC |

Os dois estão **com a expiração no passado**, o que bate com o 10102. `casa-teste-001` é de 25/11, de uma
tentativa anterior (provavelmente de outra sessão); não foi criado neste trabalho.

Ponto que ainda não fecha: a expiração de `casa-cangaiba-01` (23/12 10:37 UTC) é **anterior** à criação do
estabelecimento (23/12, por volta das 18h10 UTC) e anterior ao teste que deu certo às 18h24. Ou a coluna não
mostra o que o nome diz, ou a tabela trata fuso de um jeito próprio. Não dá para resolver isso por print.

Caminho a testar em seguida: a aba **"Vincular estabelecimento"**, ao lado de "Gerenciar estabelecimentos em
lote" — é a ação que o próprio erro descreve como ausente ou vencida. As ações por linha são **Editar** e
**Desvincular**.

**Cuidado:** essa tabela mostra o token em texto. É segredo; não deve ser copiado para conversa nenhuma. O
painel pega o token sozinho pela API quando a autorização está válida, então não precisamos do valor à mão.
