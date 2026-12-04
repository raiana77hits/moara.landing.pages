# Relatório de continuidade — Casa de Embalagens Cangaíba
Atualizado em 4/12/2026 (segunda sessão do dia: correção do `details` do iFood). Para continuar em outra sessão: cole este arquivo no início da conversa.
Nenhuma senha, token ou chave está neste documento (e nunca devem ser pedidos ou escritos no chat).

## 1. Como trabalhar com a dona do projeto
- Responder em português, curto, um passo de cada vez. Ela costuma estar cansada e não é técnica.
- Nunca pedir nem repetir segredos. Credenciais ela digita sozinha no `config.json`.
- Nada é escrito em loja real (iFood, 99Food, Nuvemshop) sem prévia e OK explícito dela.
- Regras de preço: Gestor Z é o oficial; site = Gestor Z; iFood/99 = Gestor Z ÷ 0,70 (tolerância R$ 0,05).
- Não alterar preço, estoque ou código de barras; não apagar/desativar produtos no projeto de catálogo.
- Não contratar serviço pago sem autorização. Não misturar dados da Vibe Pet com os da Casa de Embalagens.
- 202 do iFood não é prova de publicação.

## 2. O sistema
- Painel local `painel-estoque/` (Python stdlib + SQLite + HTML/JS estático), em `127.0.0.1:8765` no PC dela (Windows); celular via Tailscale.
- Escopo: controle de estoque, integrado a Nuvemshop, iFood (API de Item, homologada, loja real com travas) e 99Food.
- Repositório: `raiana77hits/moara.landing.pages`, branch `claude/admiring-euler-upix5g` (tudo commitado e enviado). Entregas em zip cumulativos; último: v9.51.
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
- **Risco no nosso código (CORRIGIDO em 4/12, com aprovação dela):** `ifood_item_corpo` mandava `details` em todo POST (`description` = nome, `imageUrl` quando a Nuvemshop tinha foto), inclusive no modo "Zerar e desativar". Era a explicação mais provável para "Detalhes do Produto foi alterado para ''" no histórico. Ver seção 4b.

## 4b. Correção aplicada em 4/12 (nada foi enviado ao iFood)
Arquivos: `painel-estoque/painel.py`, `painel-estoque/static/index.html`, detalhes na seção 13 do `DIAGNOSTICO-CATALOGO-IFOOD.md`.
- `details` (foto, unidade, categoria) só vai em produto que **ainda não está** no catálogo do iFood; `description` não é mais enviado (antes repetia o nome).
- Produto que já está no iFood vai por **PATCH** nos modos "Atualizar produto" e "Zerar e desativar" (PATCH altera só o que é enviado). POST fica para produto novo e para a carga completa da loja de teste.
- `ja_no_ifood()`: canal `ifood`, histórico de envio real ou presença na exportação do portal (EAN sem zeros à esquerda).
- Tela: aviso quando um produto já no iFood for por POST; nota de que foto/descrição/categoria não vão; campos de categoria só aparecem quando os detalhes realmente são enviados. A prévia conta `por_patch`, `por_post` e `detalhes_enviados`.
- Testado com banco temporário (todos os modos; nenhum item já existente leva `details`, e desativar/atualizar vão por PATCH).
- **Falta confirmar na loja real:** se o iFood aceita `active` no PATCH. Primeiro envio depois da mudança: **1 produto só**, conferindo no portal.

## 5. Onde paramos / pendências
**Aguardando resposta dela**
1. ~~Mudar o painel para não mandar `details` no dia a dia~~ — **aprovado e feito em 4/12** (seção 4b).
2. Posso começar a fase 1 (área de qualidade + nomes comerciais), sem enviar nada ao iFood?
3. Para os 1.048 itens sem foto: ela tem fotos ou catálogos de fornecedores?
4. Onde está o código do painel da Vibe Petz com API (só vimos resumos de sessões)?
5. Autoriza, no piloto, 1 envio de teste de `details` em 1 produto real?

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
