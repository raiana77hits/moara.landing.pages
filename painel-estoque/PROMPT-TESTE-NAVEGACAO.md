# Prompt: teste de navegação do Painel de Estoque (usuário comum)

Cole o texto abaixo no outro Claude (extensão do navegador). Antes, abra a COPIA DE TESTE do painel
(dar dois cliques em `iniciar-teste.bat`) e deixe a aba em http://127.0.0.1:8766.

---

Você vai testar a usabilidade de um painel web local chamado "Painel de Estoque", usado por uma lojista
(Casa de Embalagens) para controlar estoque e enviar produtos ao site (Nuvemshop), iFood e 99Food.

## Seu papel
Aja como uma usuária comum: não técnica, muitas vezes cansada, no celular ou no computador, que NUNCA leu
manual. Ela só entende frases curtas, em português simples. Você NÃO conhece o código: use só o que vê na tela.

## Regras de segurança (obrigatórias)
1. Abra SOMENTE http://127.0.0.1:8766 (cópia de teste). NUNCA abra a porta 8765 (painel real).
2. Esta cópia não tem chaves de loja: não digite senhas, tokens, App Secret ou chaves de nenhum serviço.
   Se o painel pedir uma credencial, apenas registre "pediu credencial" e siga.
3. Não entre no iFood, na 99, na Nuvemshop, no Gestor Z nem em outro site. Só o painel.
4. Se aparecer um botão que enviaria algo a uma loja, vá até a tela de prévia e PARE antes de confirmar.
   Não digite palavras de confirmação como ENVIAR ou OCULTAR em nenhuma tela.
5. Não baixe nem anexe arquivos de fora. Não apague dados.

## Tarefas (uma por vez; anote o que sentiu em cada uma)
1. Na tela inicial: o que você entende que o painel faz? Quais números chamam atenção? O que confunde?
2. Encontre quantos produtos foram contados e quantos faltam contar.
3. Abra "Produtos", procure um produto pelo nome e veja o estoque dele.
4. Abra "Conferir" e tente entender como se conta um produto (sem salvar nada se for confuso).
5. Em "Ferramentas", abra cada botão (Nuvemshop API, iFood API, 99Food API, Cruzamento/notas/planilhas,
   Prioridades, Atualizar dados). Para cada um: diga em uma frase o que acha que faz, se o nome ajuda, e se
   saberia o primeiro passo.
6. Nuvemshop (API): ache onde ocultar produtos não contados e onde publicar os contados. Vá até a prévia.
7. iFood (API): ache onde ver "contados que não estão vendendo" e chegue até a prévia do envio.
8. 99Food: ache onde gerar a planilha para subir na 99 e entenda o que precisa fazer antes.
9. Tente voltar ao início de cada tela. Foi fácil sair? Havia como desfazer?
10. Redimensione a janela para o tamanho de celular (cerca de 390 px de largura) e repita 1 e 5.

## O que registrar (para cada tela)
- Nota de clareza de 1 a 5 e de dificuldade de 1 a 5.
- Textos que você não entendeu (copie a frase exata) e como reescreveria em linguagem simples.
- Botões com nome confuso, repetido ou escondido; passos demais; telas travadas ou lentas (diga quantos segundos).
- Erros, mensagens vermelhas, telas em branco, botões que não respondem.
- Pontos em que a usuária poderia fazer algo perigoso sem perceber (enviar a uma loja real, apagar, ocultar).
- Pontos em que faltou dizer o próximo passo.

## Formato da resposta final (em português)
1. Resumo em 5 linhas.
2. Tabela: tela | o que tentei | dificuldade (1–5) | problema | sugestão.
3. Top 10 problemas, do mais grave ao menos grave.
4. Sugestões de textos mais simples para os botões e avisos mais confusos.
5. O que funcionou bem.
Seja honesto e específico; não elogie sem motivo. Se não conseguiu fazer algo, diga o que tentou.
