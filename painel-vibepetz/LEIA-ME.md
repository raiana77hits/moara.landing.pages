# Painel de Estoque · Vibe Pet

Cadastro central dos produtos da Vibe Pet, com a situação de cada um na **Anota Aí**, no **iFood**
e na **99Food**. Roda só neste computador. **Não altera nada nas lojas online.**

A Vibe Pet não tem Nuvemshop nem sistema de caixa: o painel é alimentado pela **planilha de
estoque geral** da loja. As telas que não servem para cá (Nuvemshop, vendas do caixa, notas de
entrada, estoque estimado) ficam escondidas.

É o mesmo painel da Casa de Embalagens, em pasta separada: **banco de dados próprio, porta própria
e cores próprias**. Os dois podem ficar abertos ao mesmo tempo; um não enxerga o outro.

| | Casa de Embalagens | Vibe Pet |
|---|---|---|
| Pasta | `painel-estoque` | `painel-vibepetz` |
| Endereço | http://127.0.0.1:8765 | **http://127.0.0.1:8766** |
| Banco | o `banco.db` da pasta dela | o `banco.db` desta pasta |
| Celular (Tailscale) | `https://...ts.net` | `https://...ts.net:8443` |

## Como abrir (Windows)

1. O Python já está instalado por causa do outro painel. Se precisar de novo:
   https://www.python.org/downloads/ (marque "Add python.exe to PATH").
2. Dê dois cliques em `iniciar.bat`.
3. O painel abre no navegador em http://127.0.0.1:8766. Deixe a janela preta aberta enquanto usa.

Se aparecer "porta ocupada", é porque este painel já está aberto em outra janela preta. Feche
todas as janelas pretas **deste** painel e abra o `iniciar.bat` de novo.

## O arquivo `marca.json` (nome, cores, porta)

Tudo o que é "a cara" deste painel está em **um arquivo só**, o `marca.json`. Nada de nome de loja
escrito no meio do programa. Abra no Bloco de Notas para mudar:

```json
{
  "loja": "Vibe Pet",
  "titulo": "Painel de Estoque",
  "porta": 8766,
  "divisor_apps": 0.70,
  "arredondar_preco": "cima",
  "canais": ["ifood", "99food"],
  "destinos": ["anota", "ifood", "n99"],
  "cores": { "principal": "#1E3FAE", "escuro": "#152E86", "suave": "#E6ECFB", "apoio": "#B07A00" }
}
```

- **loja / titulo**: aparecem no topo da tela, na aba do navegador e na tela de senha.
- **porta**: o número do endereço. Só mude se precisar; tem que ser diferente da do outro painel.
- **divisor_apps**: a conta do preço dos apps. 0,70 significa *preço do Gestor Z ÷ 0,70*.
- **arredondar_preco**: `"cima"` sempre sobe para o centavo seguinte (R$ 20,00 ÷ 0,70 = 28,5714
  vira **28,58**); `"normal"` arredonda do jeito comum (28,57). A Vibe Pet usa `"cima"`.
- **usa_caixa**: `false` esconde tudo que depende de sistema de caixa (vendas, notas de entrada,
  estoque estimado, prioridades e a importação do Gestor Z). A Vibe Pet usa `false`.
- **usa_planilha_geral**: `true` liga a importação da planilha de estoque geral.
- **canais**: quais lojas este painel acompanha, entre `anota`, `nuvemshop`, `ifood` e `99food`.
  O que não estiver na lista some da tela (cartões, filtros, etiquetas e ferramentas daquela loja).
- **destinos**: quais lojas aparecem em "Contados ainda não enviados", entre `anota` (Anota Aí),
  `ifood`, `n99` (99Food) e `site` (Nuvemshop).
- **cores**: use o formato `#RRGGBB`.

Depois de salvar: feche a janela preta, abra o `iniciar.bat` de novo e dê **Ctrl+F5** no navegador.
Se escrever algo errado (uma cor inválida, por exemplo), o painel **não quebra**: ele usa o valor
padrão e escreve o aviso na janela preta.

## A planilha de estoque geral (é por aqui que tudo entra)

Em **Ferramentas → Atualizar dados → Planilha de estoque geral da loja**:

1. Diga **o dia em que a contagem foi feita** (não é a data de hoje: é o dia em que a loja contou).
2. Escolha o arquivo `.xlsx`.

O painel lê, de cada linha: nome, código de barras, preço e quantidade da loja, se está no Anota
Aí (com preço, categoria e foto), e a situação no iFood (código, nome, preço e quantidade).
Pode reenviar o mesmo arquivo quantas vezes quiser: ele **atualiza**, não duplica.

O que o painel **não inventa**: célula vazia continua vazia. Os granéis que estão só no Anota e no
iFood entram sem preço e **sem contagem**, e aparecem em "Falta conferir".

Colunas que ele procura (pelo nome do título, em qualquer ordem): Grupo · Nome no estoque da loja ·
Código loja / EAN · Preço loja · Qtd loja · Categoria no Anota · Nome no Anota · Preço Anota ·
No Anota? · Código no iFood · Nome no iFood · Situação no iFood · Preço iFood atual · Qtd iFood ·
Foto no Drive? · Arquivo da foto · Foto no Anota?

> Na planilha de 04/11 os títulos "Categoria no Anota" e "Nome no Anota" estão trocados. O painel
> percebe sozinho (categoria se repete muito, nome quase não se repete) e arruma.

## Os botões de "Precisa de atenção"

Os blocos coloridos da tela inicial são atalhos para as mesmas listas da sua planilha:

| Botão | O que mostra |
|---|---|
| Novos itens (fotos) | produtos criados pela aba "Novos itens (fotos …)" da planilha |
| Estoque geral | todos os produtos do painel |
| Falta no iFood | produto da loja que **não está à venda** no iFood (fora, em análise ou recusado) |
| Falta no Anota Aí | produto da loja que não está no cardápio da Anota Aí |
| Falta no estoque da loja | está no app mas não no estoque da loja (sem preço e sem contagem) |
| Preços diferentes | Anota Aí diferente do preço da loja, ou app diferente de preço ÷ 0,70 |
| Sem foto | sem foto no painel e sem foto no Drive |
| Sem preço | preço em branco ou zero |
| Sem código EAN | sem código de barras real (vazio ou começando com 2) |
| Cadastrado hoje | produtos criados hoje |
| Em nenhuma loja online | não está no Anota Aí, no iFood nem na 99Food |

A planilha também pode trazer a aba **"Novos itens (fotos …)"** (colunas: Nome como está na
embalagem, EAN, Categoria sugerida no Anota, Foto da frente, Foto do código de barras,
Observação, Preço loja, Qtd loja). Ao importar, o painel cria esses produtos e eles ficam no
botão "Novos itens (fotos)". Produto que já existe não é duplicado.

## Fotos: tirar na hora ou subir as que você já tem

Em cada produto (no computador e no celular) há dois botões lado a lado:
**📷 Tirar foto** (abre a câmera) e **📁 Escolher foto pronta** (abre os arquivos do aparelho).

Para subir **muitas de uma vez**: Ferramentas → **📁 Subir fotos do computador**. Escolha a pasta
inteira de fotos; o painel descobre de qual produto é cada arquivo **pelo nome dele**, nesta ordem:

1. o nome exato que está na coluna "Arquivo da foto" da planilha;
2. o código de barras nos números do nome (`7898104093645.jpeg`);
3. o SKU;
4. o código do iFood (os `SM…` dos granéis).

Antes de salvar ele mostra a lista: quantas casaram, quantas vão **trocar** uma foto que já existe
e quais não deu para casar (com o nome do arquivo, para você renomear e tentar de novo).

As fotos ficam **só no painel** (pasta `fotos`, ao lado do `banco.db`). Nada é enviado para o iFood,
para a 99Food nem para a Anota Aí.

## Código de barras inventado trava a planilha do iFood

O iFood confere o **dígito verificador** de cada código de barras da planilha. Se vier um código
inventado (daqueles de 9 dígitos que a gente põe na planilha só para ter alguma coisa ali),
ele pode recusar o arquivo inteiro, sem avisar direito o motivo.

O painel agora só manda código que passa nessa conta. O que não passa fica de fora, e aparece
no aviso amarelo **com o código errado junto do nome**, assim:

    petiscos dreamies salmão 40g (código 896029021569)

Para resolver cada um, escolha um caminho:

- **Faltou um dígito**: o exemplo acima é o EAN `7896029021569` sem o `7` da frente. Corrija na
  planilha de estoque geral e importe de novo.
- **O produto não tem código de barras mesmo** (granel, rodo, vassoura): deixe o código vazio na
  planilha e cadastre esse item à mão no portal do iFood, pela biblioteca deles.

## Fotos na internet (Cloudinary)

O iFood só aceita a foto do produto por um **endereço público na internet**. As fotos tiradas no
painel ficam no seu computador, num endereço que só ele abre — por isso elas precisam ser
hospedadas antes.

**Ferramentas > ☁️ Fotos na internet (Cloudinary).**

1. **Conectar**: cole o Cloud name, a API Key e o API Secret (estão em Settings > API Keys no
   site do Cloudinary). As chaves ficam **só no seu computador**, no `config.json`, e o painel
   testa a conexão antes de guardar.
2. **Pasta da loja**: cada cliente tem a sua pasta dentro da mesma conta
   (`vibe-pet/produtos`, `casa-de-embalagens/produtos`). As fotos de um cliente nunca se
   misturam com as de outro.
3. **Escolher e enviar**: marque as fotos, digite **ENVIAR** e confirme.

Enquanto envia, a tela mostra **"Enviando 12 de 37"** com o nome do produto da vez e uma barra
que vai enchendo. Se alguma foto falhar, o contador avisa quantas deram erro — e no fim o painel
lista cada uma com o motivo. Envio de 37 fotos leva alguns minutos; é normal.

Travas de segurança:

- O **primeiro envio é de no máximo 3 fotos**, para você conferir o resultado antes do resto.
  Depois disso o limite sobe para 50 por vez.
- Sem digitar ENVIAR, não envia.
- **Hospedar a foto não manda nada ao iFood.** São dois passos separados: primeiro a foto ganha
  um endereço na internet, depois você decide enviá-la ao iFood pela tela do iFood.

## Melhorar a apresentação no iFood (nome, descrição e foto)

Na tela **Ferramentas > 🍔 iFood (API)**, parte 2, existe a opção **"Melhorar a apresentação"**.

Ela serve para produto que **já está no iFood** e manda só três coisas: o **nome padronizado**, a
**descrição** e a **foto hospedada** no Cloudinary.

O envio vai por **PATCH**, que é o que a documentação do iFood indica para "alterar detalhes do produto
(nome, descrição, marca)". No PATCH **só o código de barras é obrigatório e tudo o que não é enviado o
iFood preserva**. Por isso preço, estoque e "está à venda" **nem entram no envio** e continuam exatamente
como estão publicados.

É a diferença para a opção "Enviar o produto completo", que usa POST: POST é envio completo e **zera o
que não for enviado**. Até a versão 24 este modo usava POST e copiava preço e estoque do catálogo lido;
agora não precisa mais copiar nada.

Um produto só entra nesse envio se tiver **descrição escrita no painel** e **foto na internet**. Sem
um dos dois, o painel recusa e diz qual falta.

Como esse modo não mexe em preço nem em estoque, ele **não tem a trava de 1 produto no primeiro
envio** — vai em lote desde o começo. Continua exigindo digitar **ENVIAR**.

Na lista de produtos, o texto embaixo de cada um **muda conforme o modo escolhido**. Em "Atualizar
produto" ele mostra em vermelho o que mudaria de preço e estoque. Em "Melhorar a apresentação" ele
mostra em verde que só vão nome, descrição e foto. Se você trocar o modo, a lista se redesenha.

### Colar uma lista de códigos de barras

Os botões de "Escolher sem digitar" montam listas por regra (contados hoje, preço diferente, etc.).
Quando você quer enviar **exatamente** os produtos que conferiu, e nem um a mais, use
**📋 Colar uma lista de códigos de barras**, logo abaixo desses botões.

Você pode **colar** os códigos (separados por espaço, vírgula ou um por linha) ou clicar em
**📄 Escolher arquivo** e anexar um `.txt` ou `.csv` — o painel lê os códigos do arquivo e preenche
o campo sozinho. Depois clique em **Usar esta lista**. O painel
marca só esses. É o jeito seguro de enviar um lote aprovado, sem depender de um filtro que possa
pegar produto a mais.

Se um produto da lista não aparecer, em geral é porque ele **já foi enviado à loja real** depois da
última contagem: marque **"Mostrar também os que já enviei à loja real"** para vê-lo.

### Trava para testes: PAINEL_SEM_ENVIO

Se a variável `PAINEL_SEM_ENVIO=1` estiver ligada, **nenhum envio sai do painel**, nem para a loja de
teste. Serve para quem está mexendo no programa não publicar numa loja de verdade por acidente.

No uso normal, no computador da loja, essa variável não existe e tudo funciona.

## Preço nos aplicativos e exceções autorizadas

O preço que vai para o iFood e para a 99Food é o **preço da loja dividido pelo divisor do
`marca.json`** (0,7). O Anota Aí usa o preço da loja, sem divisão.

O arredondamento vem do `marca.json`. A Vibe Pet usa **`cima`**, que é o padrão comercial da loja:

| `arredondar_preco` | 20,00 ÷ 0,7 vira |
| --- | --- |
| `normal` | 28,57 (arredondamento convencional, duas casas) |
| `cima` | 28,58 (sempre sobe para o centavo seguinte) |

### Margem de arredondamento comercial

A conta ÷ 0,7 quase nunca dá um número redondo: 20,00 vira 28,58, 11,00 vira 15,72. Na prática a loja
arredonda esses centavos — para 50, para 99, para o número inteiro.

Por isso o painel tem a **`margem_preco`** no `marca.json`. A Vibe Pet usa **0,49**: qualquer diferença
de até 49 centavos, para mais ou para menos, é arredondamento normal da loja e **não aparece como preço
errado**. Só passa disso é que o painel aponta.

| `margem_preco` | 20,00 ÷ 0,7 = 28,58. O painel reclama de... |
| --- | --- |
| `0.05` | qualquer coisa fora de 28,53 a 28,63 |
| `0.49` | só fora de 28,09 a 29,07 |

Isso vale nos dois lugares onde o painel compara preço: o filtro **"preços diferentes"** e a conferência
com o catálogo do iFood.

**Exceção autorizada por produto:** na ficha do produto dá para gravar um preço fixo para os
apps, que passa por cima da regra. O painel **exige um motivo escrito** — sem motivo, recusa. A
exceção aparece como aviso na tela de envio do iFood, para ninguém mandar sem perceber.

## Descrição do produto (é ela que vai para o iFood)

Cada produto tem agora um campo **Descrição**. É esse texto que o painel manda no campo
`details.description` da API do iFood. Antes ia só o nome do produto repetido, que não ajudava
ninguém a decidir a compra.

Onde mexer:

- **Na ficha do produto**: abra o produto, clique em **✏️ Editar produto** e escreva no campo
  **Descrição (vai para o iFood)**. Cabem até 8.000 letras.
- **Em lote, por planilha**: a planilha de estoque geral aceita uma coluna **Descrição**.
  Importe e todos os produtos daquela planilha recebem a descrição de uma vez.
- **Para achar os que faltam**: na lista de produtos, filtro **Sem descrição**, no grupo Cadastro.

A descrição também sai no **Baixar lista (CSV)**, para você revisar tudo no Excel.

## Conferir o painel contra o catálogo do iFood

O iFood recusa um item dizendo **"item já cadastrado"** quando ele já existe na loja.
Isso acontecia porque o painel só sabia casar os produtos pelo **código de barras**, e no iFood
as rações a granel estão cadastradas com o **código da biblioteca dele** (`SM00201162440` e
parecidos), sem código de barras nenhum. O painel não casava, achava que o item era novo, e o
iFood recusava.

Agora o painel casa de três jeitos, nesta ordem: **código de barras → código da biblioteca do
iFood → nome igual** (sem acento e sem as palavrinhas, para "Raçao Golden" bater com
"Ração Golden").

Para ver onde os dois discordam: **Ferramentas > Planilhas dos apps > 1. Catálogo do iFood >
🔀 Conferir o que o painel e o iFood discordam**. Sai em três listas:

| Lista | O que fazer |
| --- | --- |
| Já estão no iFood, mas o painel achava que não | Nada: o painel se corrigiu sozinho, eram esses que davam "item já cadastrado" |
| Estão no iFood e não existem no painel | Falta na sua planilha de estoque geral, ou o nome está muito diferente |
| Estão no painel e não achei no iFood | São os realmente novos, esses o iFood cadastra |

Dá para baixar a comparação inteira em CSV para abrir no Excel.

Depois de atualizar o painel, **o catálogo do iFood precisa ser lido de novo** (o painel limpa o
que tinha guardado, porque antes ele jogava fora os códigos `SM…`).

## Como saber se a versao nova esta valendo

Depois de copiar os arquivos novos, **feche a janela preta e abra o `iniciar.bat` de novo**.
Trocar os arquivos com o painel aberto nao adianta: quem responde e o programa que ja esta rodando.

Para conferir, veja em dois lugares:

- **Na janela preta**, logo que abre, aparece `Versao do programa: 11 | Pasta: ...`.
- **No painel**, na tela Inicio, bem no fim da pagina: `tela versao X - programa versao Y`
  e a pasta do programa. Se os dois numeros forem diferentes, a janela preta e antiga.

O `iniciar.bat` agora fecha sozinho um painel antigo que ainda esteja segurando a porta.
Se precisar fechar na mao, use o `parar-painel.bat`.

## Os modelos de planilha do iFood e da 99Food

Para gerar a planilha que você sobe no portal do iFood (ou da 99Food), o painel precisa do
**modelo**: a planilha em branco que o próprio portal manda baixar. Ela fica na pasta
`static/modelos` deste painel, com estes nomes:

| Arquivo | Para que serve |
| --- | --- |
| `ifood_planilha_modelo.xlsx` | planilha do iFood |
| `n99_editar_modelo.xlsx` | planilha da 99Food, para editar itens |
| `n99_adicionar_modelo.xlsx` | planilha da 99Food, para adicionar itens |

Se faltar algum, o painel resolve de três jeitos, nesta ordem:

1. **Acha sozinho**: ele procura as outras pastas de painel do computador (ao lado desta, e dentro
   da Área de Trabalho, Documentos, Downloads e da sua pasta de usuário), pega a cópia de lá e
   guarda aqui. Você não precisa fazer nada.
2. **Você envia pela tela**: em **Ferramentas > Planilhas dos apps** aparece o aviso
   "Falta o modelo" com o botão **📁 Enviar o modelo**. Escolha o arquivo e pronto, fica guardado.
3. **Você copia à mão**: coloque o arquivo na pasta `static/modelos` deste painel.

Esses arquivos não vêm no zip porque são planilhas, e o painel não guarda planilhas junto
com o programa.

## Marcar à mão se o produto está numa loja online

Na lista de produtos, as etiquetas das colunas **Anota Aí**, **iFood** e **99Food** são botões.
Clique numa delas e escolha:

- 🟢 **à venda** — está no cardápio e o cliente consegue comprar
- 🔴 **fora de venda** — está cadastrado lá, mas pausado
- ⚪ **não está** — não existe nessa loja

Isso muda **só no painel**: nada é enviado para o Anota Aí, o iFood nem a 99Food. A mudança
fica registrada no histórico do produto.

Serve principalmente para o **Anota Aí**, que não tem catálogo para o painel ler: você corrige
no app deles e marca aqui. Para o iFood e a 99Food dá para marcar também, mas da próxima vez
que você ler o catálogo deles a situação volta a ser a que o catálogo diz.

Produto com mais de uma variação na mesma loja não tem esse botão: esse precisa ser ajustado
no painel da loja.

## Apagar um produto do painel (e trazer de volta)

Abra o produto, desça até o fim da ficha e clique em **🗑️ Apagar este produto do painel**.
O painel pergunta se é isso mesmo antes de apagar.

O produto sai **só do painel**. Nada é apagado no iFood, na 99Food nem na Anota Aí: lá continua
exatamente como estava.

Deu errado? Logo depois de apagar aparece uma barrinha embaixo da tela com **Trazer de volta**.
Se você já fechou essa barrinha, vá em **Ferramentas > 🗑️ Lixeira: produtos apagados** e clique
em **Trazer de volta** na linha do produto. Volta tudo: contagem, preço, foto, lojas e histórico.

Atenção: se o produto ainda estiver na planilha de estoque geral, na próxima importação ele
entra de novo no painel. Para sumir de vez, tire a linha dele da planilha também.

## O que já funciona e o que falta ligar

Funciona desde agora: produtos, conferência pelo celular, notas e vendas, estoque estimado,
prioridades, cruzamento de preços, planilhas e as telas de envio (com prévia).

Falta, e fazemos juntas, uma coisa de cada vez:

1. **iFood (API)**: a Vibe Pet precisa do **aplicativo dela** no Portal do Parceiro e da
   homologação do módulo Item. As chaves da Casa de Embalagens **não servem** aqui.
2. **99Food**: importar o catálogo quando a loja abrir (o modelo de planilha ainda não chegou).
3. **Anota Aí**: hoje os dados dela entram pela planilha. Integração automática depende de a
   Anota Aí liberar uma API de cardápio para o lojista — ainda não confirmado.

**A pasta `static/modelos` não veio neste pacote** (são as planilhas-modelo do iFood e da 99).
Quando for usar *Planilhas dos apps*, copie a pasta `static\modelos` do painel da Casa de
Embalagens para a pasta `static` deste painel. Se esquecer, o painel avisa em português.

## Senha e acesso pelo celular

A senha deste painel é **separada** da do outro.

1. **Senha:** dois cliques em `definir-senha.bat`, mínimo de 8 caracteres.
2. **Túnel:** com o painel aberto, dois cliques em `conectar-celular.bat`. Ele usa a porta
   **8443**, porque a 443 já é do outro painel. O endereço termina com `:8443`.
3. **No celular**, com o Tailscale ligado, abra esse endereço e some `/conferir` no final.
   Depois use "Adicionar à tela inicial" para virar um ícone separado do outro painel.

O resto (câmera só com https, computador ligado, não sair da conta do Windows) é igual ao outro
painel.

## Regras que o painel respeita sempre

- **Só vale o estoque contado ou estimado do painel.** Nenhum número é inventado.
- **Preço oficial = Gestor Z** (`preco_gz`), que só muda quando você importa o cadastro.
  Esperado: iFood e 99Food = preço do Gestor Z ÷ 0,70, arredondado para cima no centavo.
- **Nada vai para loja real sem prévia e sem você confirmar.** No iFood real: o primeiro envio é
  de **1 produto**, depois no máximo 100 por vez, é preciso **digitar ENVIAR**, e a **carga
  completa (reset) nunca** é feita na loja real. Cada envio grava backup em `backups/`.
- As ferramentas da Nuvemshop continuam no programa, mas escondidas: se um dia a Vibe Pet tiver
  um site, é só acrescentar `"nuvemshop"` em `canais`.
- O iFood responde **202** e processa depois: a conferência é no Portal do Parceiro.
- Chaves e senhas ficam só no `config.json` deste computador, nunca no repositório.

## Backup

O painel guarda uma cópia do banco por dia em `backups` (as 14 mais recentes). Isso **não** protege
se o computador queimar. Para a segunda cópia, abra o `config.json` e acrescente:

```json
"pasta_backup_extra": "G:/Meu Drive/backup-painel-vibepetz"
```

Use uma pasta **diferente** da do outro painel, para um não cobrir o backup do outro.
Para restaurar: feche o painel, copie um `banco_AAAAMMDD.db` da pasta de backup para esta pasta,
renomeie para `banco.db` e abra o `iniciar.bat`.

## Abrir sozinho quando o computador liga

Igual ao outro painel, usando o `iniciar-com-windows.bat` **desta** pasta: botão direito, Criar
atalho; Windows + R, `shell:startup`, Enter; arraste o atalho para lá; Propriedades, Executar
"Minimizada". Dá para deixar os dois painéis iniciando juntos.

## Onde ficam os dados

Tudo em `banco.db`, nesta pasta, mais as fotos em `fotos` e as cópias em `backups`.
