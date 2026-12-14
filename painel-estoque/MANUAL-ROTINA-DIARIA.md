# Manual da rotina diária — Painel RayIntegration (Casa de Embalagens Cangaíba)

Mapeado em 14/12/2026, à noite, só observando, no painel em `http://127.0.0.1:8765` (tela 11.1 · programa 17).
Nenhum botão que grava em loja foi clicado. Nenhum segredo foi lido ou anotado (os campos de chave do iFood estavam vazios).

Legenda da classificação (parte C):
- **(1) Leitura/seguro**: o agente pode fazer sozinho.
- **(2) Grava em loja**: o agente prepara a prévia e para; só segue com o "pode" da Ray/Jaque.
- **(3) Depende de você**: login, captcha, SMS ou exportar arquivo de outro site.

Observação geral do painel: as janelas (modais) fecham com a tecla **Esc**. O botão "Fechar" nem sempre fechou no teste.

---

## A. Visão geral: ordem recomendada da rotina diária

1. **Checar o Dashboard** e a barra do topo (datas de leitura) → saber o que está velho. (1)
2. **Exportar do Gestor Z** o relatório de vendas do dia anterior e, se mudou, o cadastro de produtos. (3)
3. **Ferramentas → Notas e Vendas**: importar as vendas do caixa (período De/Até) e as notas de entrada novas. (1, mas só grava no painel)
4. **Ferramentas → Atualizar Dados**: importar o cadastro do Gestor Z (se houver arquivo novo) e clicar "Ler a Nuvemshop agora". (1/3)
5. **Exportar o catálogo do iFood e da 99** nos portais e subir em **Planilhas dos Apps → passo 1**. (3)
6. **Ferramentas → Cruzamento de Dados (Preços)**: ver diferenças de preço. (1)
7. **Divergências e Alertas** + **Prioridades**: listar o que precisa de atenção hoje. (1)
8. **Lojas Online → Nuvemshop**: abrir as prévias (cartões 2, 3, 5, 6, 8) e montar o resumo do que mudaria. (2: para na prévia)
9. **Lojas Online → iFood (API)**: "Ver o que seria enviado". (2: para na prévia)
10. **99Food**: gerar a planilha de teste em Planilhas dos Apps; o envio é no portal da 99. (2/3)
11. **Fila de ações**: confirmar que nada ficou rodando ou travado. (1)
12. **Verificação diária (parte G)** → mensagem "rotina OK" ou "precisa de mim".

A contagem de prateleira (Conferir Prateleira) é feita por pessoa na loja, com o celular. O agente só acompanha se está acontecendo.

---

## B. Cada passo em detalhe

### 1. Dashboard e barra do topo
- **Objetivo:** saber se os dados estão atualizados e o que precisa de atenção.
- **Onde clicar:** menu lateral **Dashboard** (endereço `/`).
- **O que mostra:**
  - Barra do topo: "Nuvemshop lida em DD/MM HH:MM · iFood e 99Food de DD/MM HH:MM · backup externo em DD/MM HH:MM". O texto é cortado na tela; passe o mouse ou leia o texto completo.
  - Bloco **Conferência**: "X de 4.146 produtos conferidos" e a % da lista.
  - Bloco **Precisa de atenção** (cartões clicáveis): Falta conferir, Já conferidos, Estoque zero, Sem estoque mas à venda, Com estoque mas fora de venda, Sem código de barras real, Fora do Gestor Z, Em nenhuma loja online, Sem foto, Fotos tiradas na prateleira, Cadastrados à mão: falta cadastrar nas lojas, Vendeu mais do que contei, Estimado em 3 ou menos.
  - Bloco **Lojas online**: um cartão por loja com "à venda agora", "lido em DD/MM HH:MM" e os botões "Ver à venda" e "Não está (N)".
- **Como saber que está atualizado:** "lido em" de Nuvemshop e iFood com a data de hoje. Backup externo de hoje.
- **No dia 14/12:** Nuvemshop lida 14/12 18:10; iFood 14/12 19:04; 99Food 07/12 19:00 (1 item à venda). A barra do topo dizia "iFood e 99Food de 12/11 18:56", data diferente dos cartões (ver Lacunas).
- **Tempo:** 1 minuto.

### 2. Exportar arquivos do Gestor Z (fora do painel)
- **Objetivo:** trazer as vendas do caixa e o cadastro com preço oficial.
- **Arquivos:**
  - **Vendas do caixa:** relatório de vendas por item. Nome típico visto no histórico: `Vendas_Produtos por Qtde Operação (UN) (17).xlsx` (formato .xlsx ou CSV).
  - **Cadastro de produtos:** CSV ou .xlsx com as colunas `id_produto, codigo, gtin, descricao, venda`.
- **Onde exportar no Gestor Z:** não foi possível ver daqui (ver Lacunas). Salvar na pasta de Downloads do computador do painel.
- **Classificação:** (3) depende de login no Gestor Z.
- **Tempo:** 5 minutos.

### 3. Ferramentas → Notas e Vendas (Estoque Estimado)
- **Objetivo:** atualizar o estoque estimado (contagem + notas − vendas).
- **Onde clicar:** menu **Ferramentas → Notas e Vendas (Estoque Estimado)**. Abas: **Importar**, **Itens das notas (N)**, **Importações**.
- **Vendas do caixa (Gestor Z):** preencher **De** e **Até** e clicar **Escolher arquivo**. Regra da tela: "Cada venda só pode ser importada uma vez: períodos não podem se cruzar." A tela mostra "Última importada até AAAA-MM-DD"; o próximo período começa no dia seguinte.
- **Notas de entrada (fornecedores):** **Escolher arquivos** (até 5 de uma vez: CSV, Excel ou PDF da nota). Pode reenviar o arquivo inteiro: só entram as notas novas. A tela mostra "Último envio de notas: DD/MM/AAAA (notas emitidas até ...)".
- **Como saber que deu certo:** na aba **Importações** aparece o arquivo novo com "N linhas · importado DD/MM HH:MM".
- **Erros possíveis:** período que cruza com uma importação anterior. Nesse caso, corrigir as datas. Não usar "Remover esta importação" sem a Ray.
- **No dia 14/12:** vendas importadas até 13/12; notas até 11/12 (emitidas até 10/12); 85 itens de nota sem vínculo com produto.
- **Classificação:** (1) grava só no painel, não em loja. O agente pode fazer se o arquivo já estiver na pasta.
- **Tempo:** 3 minutos.

### 4. Ferramentas → Atualizar Dados
- **Onde clicar:** botão **Atualizar dados** no topo, ou **Ferramentas → Atualizar Dados**.
- **Blocos da janela:**
  - **Nuvemshop:** "Lê todos os produtos do site (só leitura, leva cerca de 1 minuto)". Botão **Ler a Nuvemshop agora**.
  - **Pedidos do site:** lidos sozinhos a cada 10 minutos. Botão **Ler os pedidos agora**.
  - **Cadastro do Gestor Z:** **Escolher arquivo** (CSV/.xlsx com `id_produto, codigo, gtin, descricao, venda`).
  - **Cruzamento iFood e 99Food:** **Escolher arquivo** (CSV com `ean, gz_codigo, ifood_status, n99_status`).
- **Como saber que deu certo:** a leitura da Nuvemshop aparece em **Fila de ações → Já feitas** (ex.: "✓ 18:10 Leitura da Nuvemshop: 3971 produtos lidos"), e a data "Nuvemshop lida em" muda no topo.
- **Classificação:** (1) lê as lojas e grava no painel. Não foi clicado nesta observação.
- **Tempo:** 2 a 3 minutos.

### 5. Exportar catálogo do iFood e da 99 e subir no painel
- **Onde no painel:** **Ferramentas → Planilhas dos Apps (iFood e 99Food)**, abas **iFood ✓** e **99Food ✓**, bloco **1. Catálogo**.
- **iFood:** enviar a planilha exportada do portal do iFood que tem as colunas `ean_do_produto` e `em_venda`. Ela diz ao painel o que está em ruptura e o que já existe lá. O menu exato do portal não está escrito na tela (ver Lacunas).
- **99Food:** no portal da 99, ir em **Cardápio da loja > Editar itens em lote > link "Baixar dados de todos os itens"**. O arquivo se chama `grocery_shop_item_download....xlsx`.
- **Como saber que deu certo:** "Catálogo lido em DD/MM HH:MM" com a data de hoje.
- **Classificação:** (3) login nos portais.
- **Tempo:** 5 minutos por portal.

### 6. Ferramentas → Cruzamento de Dados (Preços)
- **Objetivo:** achar preços diferentes do preço oficial.
- **Regra da tela:** o preço oficial é o do Gestor Z. Site = preço do Gestor Z. iFood e 99Food = preço do Gestor Z ÷ 0,7. Diferenças de até R$ 0,05 não contam.
- **A tela informa os dados usados** (ex.: "Gestor Z 14/12 18:42 · Nuvemshop 14/12 18:10 · catálogo iFood 14/12 19:04 · catálogo 99 07/12 19:00") e avisa: "Para o cruzamento valer, importe o Gestor Z e os catálogos de novo."
- **Filtros:** Painel diferente do Gestor Z, Site (Nuvemshop) diferente, iFood diferente, 99Food diferente, Sem preço oficial no Gestor Z, Tudo com alerta.
- **Botões:** Marcar todos desta lista, Desmarcar, **Aplicar o preço oficial no painel (N)** (muda só no painel), Baixar esta lista (CSV). Em linhas sem preço há um campo R$ e o botão **Salvar preço** (grava no painel).
- **Importante:** "Nada é enviado por aqui." Para levar preço às lojas: Nuvemshop cartão 2, iFood (API) "Só atualizar o preço", ou Planilhas dos apps.
- **No dia 14/12:** site diferente 1, iFood diferente 15, sem preço oficial 95.
- **Classificação:** olhar é (1). "Aplicar/Salvar preço" é regra 3 do arquivo ("não altere preço"), então o agente só reporta.
- **Tempo:** 2 minutos.

### 7. Divergências e Alertas + Prioridades
- **Divergências e Alertas** (menu Conferência): cartões Estoque zero, Sem estoque mas à venda, Com estoque mas fora de venda, Vendeu mais do que contei, Estimado em 3 ou menos, Em nenhuma loja online, Fora do Gestor Z, Sem código de barras real. Tabela **Problemas** ("Só mostra. O painel não corrige nada sozinho"), com filtro e **Baixar Excel**.
- **Prioridades: Contar e Comprar** (`/prioridades`): itens para comprar, itens para contar primeiro (vendem bem e nunca foram contados), itens de nota sem vínculo, o que vende ou entrou e falta no site. Filtros: Provável falta, Conferir/comprar, Sem alerta, Parado. **Baixar (CSV)**. Os botões "Vincular os 3 seguros" e "Desfazer automáticos" gravam no painel: o agente não clica.
- **Atenção diária:** "Sem estoque, mas à venda" (risco de vender o que não tem), "Vendeu mais do que contei", "Estimado em 3 ou menos" e "Itens para contar primeiro".
- **Classificação:** (1).
- **Tempo:** 3 minutos.

### 8. Lojas Online → Nuvemshop (10 cartões)
A tela diz "Toda gravação tem prévia e desfazer". Indicadores: À venda agora, Cadastrados, Não está nessa loja, Contados e ainda não enviados.

| Cartão | O que a prévia mostrou em 14/12 | Botão final (NÃO clicar sem "pode") | Desfazer |
|---|---|---|---|
| 1. Ler a loja | Não aberto (pode já executar a leitura) | — | — |
| 2. Atualizar preço e estoque | Modo "Só atualizar o preço": 1 produto mudaria, 2.980 certos, 40 sem preço no GZ, 1.614 com variações (fazer à mão). Modo "preço + estoque": 118 mudariam. Máx. 300 por vez. | Digitar **PRECO** + "Gravar N produto(s) no site" | "Voltar ao que era antes" |
| 3. Só estoque | Modos: Só zerar o que acabou (recomendado), Zerar e repor, Enviar o estimado. Botão "Ver o que vai mudar". Prévia: 0 vão mudar, 602 certos, 133 conferidos que não estão no site, 172 fora por variações. "Nada para mudar agora." | (aparece quando há mudança) | "Desfazer" por gravação |
| 4. Cadastrar produtos novos | 30 marcados, criados **ocultos**. Avisos "Falta: sem contagem / sem código de barras". | "Criar 30 produtos na loja (ocultos)" (sem palavra de confirmação) | "Apagar esses produtos da loja" |
| 5. Mostrar no site | 319 ocultos; 100 podem ser publicados; fora: 1 sem preço, 3 contagem zero, 138 sem foto, 77 com variações. Máx. 60 (60 já vêm marcados). | "Publicar 60 produtos no site" (sem palavra de confirmação) | "Ocultar de novo" |
| 6. Tirar do ar | 0 publicados não contados; 532 contados continuam. "Nada para ocultar." | — | "Mostrar de novo no site" |
| 7. Enviar fotos | **Erro na tela:** "previa_fotos() missing 1 required positional argument: 'periodo'" | — | — |
| 8. Trocar fotos antigas | 178 com foto nova; 68 já atualizados; 8 sem foto no site; 9 fora (duplicados). Começa com 1 marcado, máx. 30. Foto antiga vai para `backups/fotos_antigas`. | "Trocar N foto(s) no site" | "Desfazer uma troca" |
| 9. Organizar categorias | Sugestões: alta 69, média 43, baixa 88; 4 sem sugestão. "Nada vai para a loja." | "Aplicar as 69 de confiança alta" (grava no painel) | — |
| 10. Nome, descrição e categoria | 3.021 produtos (mostra 100); 1.614 com variações fora. Máx. 100. | Digitar **EDITAR** + "Gravar N no site" | "Desfazer" |

- **Atenção:** os cartões 4 e 5 vêm com muitos itens já marcados e **não pedem palavra de confirmação**. Um clique grava. A própria tela recomenda testar com 1 ou 2 itens primeiro.
- **Classificação:** abrir a prévia é (1); qualquer botão final é (2).
- **Tempo:** 5 minutos para abrir todas as prévias.

### 9. Lojas Online → iFood → iFood (API)
- **Passo 1, Conectar:** escolher Chaves da loja de teste ou Chaves da loja real (as chaves ficam no `config.json` do computador). Botões **Salvar e testar** e **Só testar**. O agente nunca digita nada aqui; no máximo usa **Só testar** com os campos vazios, se você autorizar.
- **Passo 2, Enviar produtos:** destino **Loja de teste** (padrão, faixa verde "nada vai para clientes") ou **Loja REAL** (o primeiro envio é de 1 produto só; depois até 100; carga completa nunca na real).
  - Modos: **Atualizar produto** (preço ÷ 0,70, estoque e ativo; sem contagem muda só o preço), **Só atualizar o preço**, **Zerar e desativar** (tirar do ar), **Enviar o produto completo** (produto novo), **Carga completa** (só loja de teste, cuidado).
  - Preço promocional (opcional).
  - Atalhos: "▶ Colocar à venda no iFood o que já contei", "Contados hoje", "Atualizar preço e estoque do iFood", "Tirar do iFood o que ainda não contei", "Estoque zero: desativar".
  - **Mais opções** (listas): Contados desde o último envio ao iFood; Cadastrados à mão no painel; Estoque mudou por nota ou venda depois da contagem; Todos os contados; Estão no site e não estão no iFood; Estão no iFood e não estão na 99Food; Não estão no iFood; Comparar Site × iFood × 99.
  - Final: **Ver o que seria enviado** (prévia) e **Enviar para a loja de teste/real** (grava).
- **Classificação:** "Ver o que seria enviado" é (1). Enviar é (2). Os atalhos azuis com ▶ não foram clicados (ver Lacunas).
- **Alternativa por planilha:** Planilhas dos Apps → iFood: 809 produtos (780 já no iFood, 29 novos), 99 com estoque 0, 1 em ruptura que volta. Fora: 1 em ruptura sem contagem, 19 sem preço, 92 sem código de barras válido. Botões **Baixar planilha** e **Baixar lista para conferir**; marcar envio com "Já enviei: marcar agora". A planilha é subida no portal do iFood (importação por planilha).

### 10. 99Food
- A tela diz: "A 99Food recebe apenas planilha: o painel não envia nada direto para ela."
- **99Food (API): prévia** é só prévia, com envio travado. Listas: Contados hoje, Cadastrados à mão no painel, Estoque zero: desativar na 99, Preço ou estoque diferente da 99, Não estão no catálogo da 99. Botão **Ver o que seria enviado**.
- **Planilhas dos Apps → 99Food:**
  - Regra de preço ÷ 0,70 (+42,86%). Opção "Zerar tudo que NÃO foi contado".
  - **Montar o catálogo da 99 do zero** (para loja vazia): 767 de 809 contados entram; 42 sem categoria ficam fora (a categoria é obrigatória na 99); 399 vão para a lista de conferir. Botões: Catálogo novo: teste (5), Catálogo novo: completa (767), Lista para conferir (399). A tela pede para testar 5 itens em "Adicionar itens em lote" antes.
  - **O que vai na planilha:** 808 novos para adicionar. Botões Editar: teste/completa, Novos: teste/completa, Lista para conferir.
- **Situação em 14/12:** a loja da 99 tem só 1 item cadastrado, e o catálogo foi lido em 07/12.
- **Classificação:** baixar planilha é (1); subir no portal é (3) e muda a loja, então precisa do seu "pode".

### 11. Fila de ações
- **Onde:** menu lateral **Fila de ações** (abre uma janela).
- **Seções:** **Agora** (o que está rodando), **Esperando (N)**, **Já feitas** (com ✓, hora e resultado).
- **Em 14/12:** nada rodando, ninguém na espera, última feita "Leitura da Nuvemshop: 3971 produtos lidos" às 18:10.
- **Aviso de 3 segundos:** não apareceu, porque nada foi executado (ver Lacunas).

### 12. Conferir Prateleira (feito na loja)
- **Onde:** botão azul **Conferir prateleira** (página `/conferir`).
- **Recursos:** Abrir a câmera para bipar, Tirar foto do código, busca por código ou nome, "Últimas contagens · N produtos já conferidos", Baixar Excel, lista por dia com lápis para editar e botão "Seu nome".
- **Situação em 14/12:** última contagem em 11/12 às 17:32. Não houve contagens em 12, 13 e 14/12.
- **Classificação:** contar é tarefa de pessoa. O agente só lê a data da última contagem.

### 13. Outros menus (papel de cada um)
- **Produtos / Todos os Produtos:** tabela completa (4.146) com filtro por categoria. **Cuidado:** o campo de estoque é digitável e os botões de status ("Clique para trocar: à venda / fora de venda") mudam na hora. O agente não clica nessa tabela.
- **Estoque Estimado** e **Imagens:** a mesma tabela, focada em estimativa e fotos. O aviso da tela: o que muda aqui fica no painel; só vai à Nuvemshop pelo botão Nuvemshop (API), ao iFood pelo iFood (API); nada vai à 99 nem ao Gestor Z.
- **Categorias:** lista das 56 categorias com quantidade de produtos.
- **Gestor Z:** "fonte do preço oficial; o painel só lê dele". Indicadores: fora do Gestor Z, sem código de barras real, cadastrados à mão. Atalhos para Cruzamento, Notas e vendas e Atualizar dados.
- **Ferramentas → Planilha para Cadastrar no Gestor Z:** baixa um .xlsx com os produtos que ainda não estão no Gestor Z, no modelo de importação.
- **Baixar Lista (CSV)** e **Baixar Fotos Tiradas** (hoje, 7 dias ou 30 dias, com "Confirmar e baixar"): downloads locais.

---

## C. Classificação de cada passo

| Passo | Classe |
|---|---|
| 1. Dashboard e datas | (1) leitura |
| 2. Exportar do Gestor Z | (3) depende de você |
| 3. Notas e Vendas: importar | (1) grava só no painel, com arquivo pronto |
| 4. Atualizar Dados: ler Nuvemshop e importar cadastro | (1) lê lojas, grava no painel |
| 5. Exportar catálogos iFood e 99 | (3) depende de você |
| 6. Cruzamento de preços: olhar | (1); aplicar preço no painel: só com o seu OK |
| 7. Alertas e Prioridades | (1) leitura |
| 8. Nuvemshop: abrir prévias | (1); botões finais: (2) |
| 9. iFood (API): ver o que seria enviado | (1); enviar: (2) |
| 10. 99Food: baixar planilha | (1); subir no portal: (2) e (3) |
| 11. Fila de ações | (1) leitura |
| 12. Conferir prateleira | pessoa na loja |
| Logins, captcha, SMS, chaves de API | (3) sempre seus |

---

## D. Dependências

- Computador do painel ligado, com o painel rodando em `http://127.0.0.1:8765` (pasta do programa: `C:\Users\bruno\Downloads\painel-estoque-v6\painel-estoque`). A forma de iniciar (iniciar.bat) não foi vista na tela.
- Tailscale ligado, se o agente acessar de fora desse computador (não verificado daqui).
- Chrome com a extensão do Claude conectada nesse computador.
- Navegador logado no Gestor Z, no Portal do Parceiro iFood e no portal da 99 (para exportar arquivos).
- Conexão com a Nuvemshop pela API: a tela mostra "Nuvemshop conectada ✓".
- Chaves do iFood já salvas no `config.json` (a tela mostra ID ✓ · segredo ✓ · loja ✓ para a loja real).

---

## E. Horários sugeridos e duração

- **Manhã (8h30):** passos 1, 4, 6, 7 e 11 (leitura e resumo). Cerca de 10 minutos de agente.
- **Depois que a Ray/Jaque exportar os arquivos (sugestão: 9h):** passos 3 e 5. Cerca de 10 minutos.
- **Fim do dia (18h30, depois das contagens):** passos 8, 9 e 10 até a prévia e mensagem com o resumo para o seu OK. Cerca de 10 minutos.
- **Rotina inteira:** cerca de 30 minutos de agente, mais 10 a 15 minutos seus para exportar arquivos e aprovar envios. Os tempos são estimativas, porque nada foi executado de verdade.

---

## F. Lacunas (não confirmado ou depende de decisão sua)

1. **Data do topo diferente:** a barra diz "iFood e 99Food de 12/11 18:56", mas os cartões dizem iFood 14/12 e 99 07/12. Provavelmente o topo se refere ao arquivo "Cruzamento iFood e 99Food" (CSV com ean, gz_codigo, ifood_status, n99_status), que não é atualizado desde 12/11. Confirmar se esse arquivo ainda é usado e de onde vem.
2. **Cartão 7 da Nuvemshop (Enviar fotos) está com erro** (`previa_fotos() missing 1 required positional argument: 'periodo'`). Parece um defeito do programa; precisa de correção antes de o agente usar.
3. **Cartão 1 (Ler a loja)** e o botão "Ler a Nuvemshop agora" não foram clicados. Falta confirmar que são só leitura e quanto tempo levam.
4. **Atalhos azuis do iFood** ("▶ Colocar à venda no iFood o que já contei", "Atualizar preço e estoque do iFood"): não dá para saber pela tela se só montam a lista ou já enviam. Na 99, os botões de lista só selecionam ("Contados hoje: 0 produtos").
5. **Aviso de 3 segundos** da Fila de ações: não apareceu porque nada foi executado.
6. **Menus exatos de exportação** no Gestor Z (vendas por item e cadastro) e no portal do iFood (planilha com `ean_do_produto` e `em_venda`): a tela não diz o caminho. A 99 está descrita na tela.
7. **99Food quase vazia** (1 item): decidir se vai montar o catálogo do zero (767 itens prontos, 42 sem categoria) e quando.
8. **Contagens paradas desde 11/12:** decidir a meta diária de contagem (há 730 itens "para contar primeiro").
9. **Seletores de categoria** nos cartões 4, 9 e 10: não ficou claro se mudar o seletor já grava no painel.
10. **Cartões 4 e 5 sem palavra de confirmação:** decidir se o agente deve sempre desmarcar tudo e deixar 1 ou 2 itens antes de pedir o seu OK.
11. **Tailscale e iniciar.bat:** não aparecem no painel; confirmar como o agente vai saber que estão ligados.

---

## G. Verificação diária (para o agente dizer "rotina OK" ou "precisa de mim")

1. **Painel abre** em `127.0.0.1:8765` e mostra o Dashboard. Se não abrir → precisa de mim (ligar o computador / iniciar.bat).
2. **"Nuvemshop lida em"** tem a data de hoje.
3. **iFood "lido em"** tem no máximo 1 dia; **99Food** idem. Se mais velho → precisa de mim (exportar catálogo).
4. **Notas e Vendas:** "Última importada até" é ontem. Se não → precisa de mim (exportar vendas do Gestor Z).
5. **Backup externo** com a data de hoje.
6. **"Sem estoque, mas à venda" = 0.** Se maior → precisa de mim (risco de vender sem ter).
7. **Fila de ações:** nada travado em "Agora" ou "Esperando" por mais de 10 minutos; nenhuma linha de erro em "Já feitas".
8. **Conferir Prateleira:** houve contagem hoje ou ontem. Se não → avisar (sem bloquear a rotina).
