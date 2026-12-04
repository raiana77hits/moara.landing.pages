# Casa de Embalagens Cangaíba — Catálogo profissional no iFood
Diagnóstico e plano (1/12/2026). **Nada foi alterado na loja real do iFood, da 99Food nem da Nuvemshop.**

Legenda: ✅ comprovado em teste real · 📄 está na documentação oficial · ❓ não confirmado

---
## 1. Estado atual do catálogo (medido na exportação do iFood de 27/11, 2.787 itens)

| Medida | Itens | % |
|---|---|---|
| Sem descrição | 1.414 | 51% |
| Sem foto | 1.048 | 38% |
| Sem marca | 857 | 31% |
| Sem departamento | 859 | 31% |
| Nome TODO EM MAIÚSCULAS | 810 | 29% |
| Nome com abreviação (C/, UN, PCT) | 267 | 10% |
| Código de barras fora do padrão (não tem 8, 12, 13 ou 14 dígitos) | 29 | 1% |
| Código interno do caixa (começa com 2) | 14 | 1% |
| EAN duplicado | 0 | — |

Os nomes que vieram da biblioteca do iFood já estão bons (ex.: "Limpador Multiuso Azulim Original Azul 500ml"). Os problemas se concentram nos itens que a própria loja cadastrou.

## 2. O que o painel envia hoje (auditoria do código)

Endpoint usado: `POST` e `PATCH /item/v1.0/ingestion/{loja}` (API de Item, módulo Groceries). Não usamos a API de Catálogo v2.

| Campo | Hoje | Situação |
|---|---|---|
| `barcode` | EAN do Gestor Z | ✅ |
| `name` | nome do Gestor Z, 150 caracteres | ✅ enviado; é o nome interno, não comercial |
| `plu` | SKU | ✅ |
| `active` | estoque > 0 | ✅ |
| `inventory.stock` | estoque estimado ou contado | ✅ |
| `prices.price` | preço oficial ÷ 0,70 | ✅ |
| `details.description` | **não é mais enviado** (antes repetia o nome) | ✅ corrigido em 4/12 |
| `details.imageUrl` | só em produto que ainda **não** está no iFood | ✅ corrigido em 4/12 |
| `details.unit`, `details.categorization` | só em produto que ainda **não** está no iFood | ✅ corrigido em 4/12 |
| `promotionPrice`, `scalePrices`, `multiple`, `channels` | não usamos | disponíveis na API |

Os envios reais feitos até agora foram de preço, estoque e ativo/inativo. O corpo com `details` (descrição, imagem, categoria) **nunca foi validado na loja real** — e, desde 4/12, só sai em produto que ainda não existe no catálogo do iFood (ver seção 13).

## 3. O que a documentação oficial diz (API de Item)
📄 Campos do corpo: `barcode` (obrigatório), `name`, `plu`, `active`, `details`, `prices`, `scalePrices`, `inventory`, `multiple`, `channels`.
📄 `details` é descrito como "category, brand, volume, unit, image, description", **sem detalhar os subcampos**. O nome exato do campo de imagem não aparece (o nome `imageUrl` não consta).
📄 O PATCH serve para "alterar detalhes do produto (nome, descrição, marca)".
📄 Resposta 202 é só "aceito para processamento". O processamento é assíncrono e pode "falhar em silêncio" (item rejeitado sem erro visível). Espere 1 a 5 minutos e confirme no Portal do Parceiro.
📄 **Não existe endpoint de status** na página de Item.
📄 Limite: não passar de **25% dos itens do catálogo em uma janela de 35 minutos** (outras páginas falam em 30). Excesso retorna 429.
📄 **Itens inativos ou com preço zero e sem atualização por 15 dias são removidos do catálogo.** Reativar exige um POST completo.
📄 `reset=true` desativa de forma permanente tudo que não está no envio. Nunca usamos na loja real.
❓ Não consta na documentação: formato e tamanho da imagem, quem controla nome/imagem/descrição da biblioteca compartilhada, o que passa por análise, cadastro de produto sem código de barras.
A página da API de Catálogo v2 (que tem upload de imagem, `imagePath`, limite de 5 MB, JPG/PNG) existe, mas não está claro que se aplica a lojas do módulo Groceries.

## 4. Comparação com a Vibe Petz
Li apenas o resultado final de duas sessões (não o código). O que existe lá:
- Campo **Descrição** por produto no painel, filtro "Sem descrição" e saída no CSV.
- Planilha de revisão com status em 3 níveis (validado com fonte / corrigido / confirmar embalagem física) e coluna de aprovação.
- Método aprendido: **usar só o nome do painel como base**, afirmar só o que está escrito, nenhum benefício inventado. A primeira versão casou nomes errados e gerou descrições de outro produto.
- Só **3 de 223** ficaram validados com fonte. O resto precisou de conferência física. Ler dados da foto da embalagem funcionou bem.
- O painel da Vibe Petz (`painel-catalogos`) **só lê planilhas**; não envia nada para o iFood.
- A API do iFood na Vibe Petz ainda está "em teste". **Não vi hospedagem de imagens** nem envio de descrição por API validado.

Conclusão: neste ponto a Casa de Embalagens está **à frente em API** (envio real validado). A Vibe Petz contribui com o **método de descrições e revisão**.

## 5. Reaproveitar, adaptar, desenvolver
**Reaproveitar já:** método de descrições e statuses; campo Descrição e filtro; planilha de revisão; backups e travas de envio real; lista de produtos por EAN.
**Adaptar:** vocabulário de padronização (embalagens: capacidade, dimensões, unidades por pacote, material, com/sem tampa); regra de fonte de informação (foto da embalagem, ficha do fornecedor).
**Desenvolver:** campos novos (nome comercial, marca, descrição, atributos confirmados, status de aprovação); área de qualidade; pipeline de imagens; hospedagem; envio só de campos novos (PATCH de `details`) com trava para não mexer em preço/estoque/ativo; comparação enviado × publicado pela exportação do iFood.

## 6. Como saberemos o que foi publicado
Não há endpoint de status. A exportação do catálogo do iFood tem as colunas `nome_do_produto`, `descricao_do_produto`, `nome_marca`, `departamento`, `categoria`, `foto_do_produto` e `data_ultima_modificacao`. Ela chega com 1 a 2 dias de atraso, mas é a **fonte para comparar o que enviamos com o que está publicado**. A conferência visual no app do consumidor continua necessária no piloto.

## 7. Riscos
1. `details.description` e a imagem podem ser ignorados ou sobrescritos pela biblioteca do iFood. Só o piloto responde.
2. 202 ≠ publicado. Item pode ser rejeitado em silêncio.
3. Regra de 15 dias: itens desativados e sem atualização saem do catálogo e perdem o cadastro. **Isso afeta os ~1.300 itens desativados em 28/11** se ficarem sem atualização.
4. Limite de 25% do catálogo por janela (aprox. 700 itens a cada 35 min com o catálogo atual).
5. Informação de produto só do nome gera descrição genérica. Atributos como "serve para micro-ondas" só podem entrar quando confirmados.
6. Imagens: qualquer tratamento tem que preservar o produto real (sem "inventar" embalagem).
7. 438 produtos sem código de barras real não entram na API de Item sem uma regra definida (❓ código interno de balança é aceito pela documentação, mas não sabemos para estes itens).

## 8. Possíveis custos (nada será contratado sem autorização)
- Hospedagem de imagens: opções gratuitas existem (a Nuvemshop já serve as fotos do site em HTTPS público; um repositório público ou hospedagem estática gratuita para as demais). Hospedagem paga: só com autorização.
- Tratamento de imagem (fundo branco, quadrado 1000×1000 JPG): feito localmente, sem custo. Geração por IA: **não recomendo**, por fidelidade ao produto.
- Tempo de conferência humana das descrições (principal custo real).

## 9. Plano de implementação (por fases, cada uma com sua aprovação)
0. Backup e separação de dados entre clientes (pastas, banco e config próprios).
1. Campos novos no banco e **área de qualidade** (os números da tabela 1, ao vivo, com filtros).
2. **Nomes comerciais**: regra determinística em cima do nome existente (sem inventar marca, medida ou quantidade), com planilha de revisão e coluna de correção.
3. **Descrições**: só fatos confirmados; statuses em 4 níveis; planilha de revisão para você aprovar.
4. **Imagens**: importar, validar (resolução, formato, tamanho), tratar, hospedar, gerar URL pública e checar acesso externo.
5. **Piloto** (7 produtos reais, escolhidos com você): envio só de `details` por PATCH, com trava que impede mudar preço/estoque/ativo; conferir no app e na exportação.
6. Atualização em massa, em lotes dentro dos limites, com resultado por produto e reenvio controlado.
7. Estrutura reaproveitável para a Humanize (núcleo comum + "pacote de segmento" para embalagens, pet etc.).

## 10. Plano de testes
- Testes automáticos com banco temporário (nomes, descrições, bloqueio de campos proibidos, limites).
- Piloto com os 7 casos pedidos: já na biblioteca, nome ruim, descrição incompleta, imagem ruim, sem imagem, não localizado, pacote com várias unidades.
- Critério para liberar o massivo: o campo enviado aparece na exportação do iFood **e** no app do consumidor.

## 11. Perguntas que preciso que você responda antes da fase 1
1. Posso começar pela **área de qualidade e pelos nomes comerciais** (sem enviar nada ao iFood)?
2. Onde estão as fotos hoje? Para as 1.048 sem foto, você tem as fotos originais ou fornecedores com catálogo de imagens?
3. O painel da Vibe Petz com API tem código em algum lugar (repositório ou zip) que eu possa ler? Só vi o resumo final das sessões.
4. Autoriza, quando chegar a hora, 1 envio piloto de `details` em 1 produto real?

---
## 12. Atualização (4/12/2026): relatório do portal iFood Developer
Fonte: relatório de leitura do portal (somente leitura, nada alterado).
- 📄 `details.imageUrl` ("Image url.") e `details.description` existem, sem regras de formato, tamanho ou HTTPS.
- ✅ Suporte (ticket 36555112): não existe endpoint de consulta após o ingestion. Oferece validar o envio por chamado.
- ❓ Não documentado: iFood ignorar foto/descrição de item casado com o catálogo global.
- 📄 POST é envio completo (campos omitidos voltam ao padrão, `null` apaga). PATCH só altera o enviado.
- Logs da API: tudo 202, exceto rajada de 429 em 28/11. Logs não guardam o corpo.

**Risco no painel:** `ifood_item_corpo` (painel.py) manda `details` em todo POST, com `description` igual ao nome e `imageUrl` só se houver foto na Nuvemshop. Pode sobrescrever/apagar foto e descrição já existentes no iFood (compatível com "Detalhes do Produto foi alterado para ''" no histórico; não confirmado).

**Proposta (aguarda aprovação):** não enviar `details` no dia a dia; usar PATCH de preço/estoque/ativo para itens existentes; abrir chamado de validação antes de qualquer piloto de imagem/descrição.

---
## 13. Correção aplicada (4/12/2026, aprovada pela dona): o painel não mexe mais em foto e descrição
Mudanças em `painel.py` e `static/index.html` (nenhum envio foi feito ao iFood):

1. **`details` nunca mais no dia a dia.** `ifood_item_corpo` passou a receber `com_detalhes` (padrão `False`). Só monta `details` (foto, unidade, categoria) para produto que **ainda não está** no catálogo do iFood, nos modos "Enviar o produto completo" e "Carga completa".
2. **`details.description` saiu de vez.** Antes repetia o nome do produto, o que sujava o catálogo e podia sobrescrever uma descrição boa. A descrição voltará na fase 3, com texto próprio e revisado.
3. **PATCH para quem já está no iFood.** A prévia decide o método item por item: produto já no catálogo vai por `PATCH` (altera só o que é enviado) nos modos "Atualizar produto" e "Zerar e desativar"; `POST` fica para produto novo e para a carga completa da loja de teste. Antes "Zerar e desativar" ia por POST **com `details`** — a explicação mais provável para "Detalhes do Produto foi alterado para ''" nos ~300 itens desativados.
4. **Como o painel sabe se o produto já está no iFood** (`ja_no_ifood`): canal `ifood`, histórico de envio à loja real, ou presença na exportação do portal (`ifood_catalogo`, comparando o EAN sem zeros à esquerda).
5. **Aviso na tela** quando um produto que já está no iFood for num POST, e nota de que foto, descrição e categoria não vão naquele envio. Os campos de departamento/categoria só aparecem quando os detalhes realmente são enviados.
6. **A prévia passou a informar** quantos itens vão por PATCH, quantos por POST e quantos levam `details` (`por_patch`, `por_post`, `detalhes_enviados`).

**A confirmar na loja real (ainda não verificado):** se o iFood aceita `active` dentro do `PATCH`. A documentação lista `active` entre os campos do corpo, mas não confirma para o PATCH. Por isso o **primeiro envio depois desta mudança deve ser de 1 produto só** (modo "Zerar e desativar" num item já desativado, ou "Atualizar produto" num item de estoque conhecido), conferindo no portal antes de seguir em lote. Se o iFood recusar, nada é aplicado (a resposta vem com erro e o backup fica em `backups/`).
