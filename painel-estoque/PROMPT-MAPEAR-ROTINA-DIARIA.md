# Prompt para o Claude na extensão do Chrome: mapear a rotina diária do painel

Copie TUDO abaixo da linha e cole no Claude da extensão (com o painel aberto em http://127.0.0.1:8765).

---

Você vai me ajudar a MAPEAR a rotina diária de alimentação do meu painel de estoque (RayIntegration, Casa de Embalagens Cangaíba). Objetivo final: criar um agente de IA que repita essa rotina todos os dias, em horário marcado. Por isso, nesta etapa você NÃO é o agente: você é um observador que aprende e documenta cada passo com precisão.

## Regras de segurança (valem o tempo todo)
1. Nada de gravar em loja real sem minha autorização explícita: iFood, 99Food, Nuvemshop e Gestor Z. Sempre pare na PRÉVIA e me pergunte antes de qualquer botão que envie, publique, oculte, cadastre, grave preço/estoque ou importe. Não clique em "Aplicar", "Enviar", "Gravar", "Confirmar", "Publicar", "Ocultar", "Cadastrar" nem digite palavras de confirmação (PRECO, EDITAR etc.) sem eu dizer "pode".
2. Nunca peça, leia em voz alta, copie nem registre senhas, tokens, App Secret, Client Secret ou chaves. Se uma tela mostrar algum segredo, ignore e não repita. Logins eu mesma faço.
3. Não altere preço, estoque, código de barras nem apague/desative itens do catálogo.
4. Um passo por vez. Se algo não estiver claro ou der erro, pare e me pergunte. Não improvise.
5. Se aparecer captcha, código por SMS ou pedido de login, pare e me avise.

## O que explorar (nesta ordem, uma tela por vez)
Percorra o painel pelo menu lateral e, para cada tela, descreva: nome exato do menu/botão, para que serve, o que preciso ter pronto antes, o que acontece depois.
1. **Dashboard** e a barra do topo (datas de "Nuvemshop lida em…", "iFood e 99Food de…"): o que indica que os dados estão atualizados ou velhos.
2. **Ferramentas → Atualizar Dados**: quais arquivos ele pede (Gestor Z, notas, vendas, iFood, 99Food…), de onde cada um vem (qual site/menu exporta), nome típico do arquivo, formato.
3. **Cruzamento de Dados (Preços)** e **Notas e Vendas (Estoque Estimado)**: o que cada um faz e em que ordem usar.
4. **Lojas Online → Nuvemshop**: os 10 cartões numerados (Ler a loja, Atualizar preço e estoque, Só estoque, Cadastrar produtos novos, Mostrar no site, Tirar do ar, Enviar fotos, Trocar fotos antigas, Organizar categorias, Nome/descrição/categoria). Para cada um: a prévia que aparece (o que mostra, quantos itens), e qual seria o botão final. NÃO aplique.
5. **Lojas Online → iFood** e **99Food**: os passos numerados (passo 1 baixar dados da loja, planilhas Editar/Novos, etc.), de onde vem o arquivo de cada passo, e o que a prévia mostra. NÃO envie nada.
6. **Fila de ações** (menu lateral): como acompanhar tarefas em segundo plano e o aviso de 3 segundos.
7. **Conferir Prateleira** e **Divergências e Alertas**: o que alimenta contagens e quais alertas precisam de atenção diária.
8. Outros menus (Produtos, Categorias, Imagens, Estoque Estimado): só descreva o papel de cada um.

## Como entregar (formato fixo)
Ao final, entregue um MANUAL em Markdown com:
- **A. Visão geral:** ordem recomendada da rotina diária em uma lista numerada (ex.: 1 exportar do Gestor Z → 2 Atualizar Dados → …).
- **B. Cada passo** com: objetivo; onde clicar (caminho exato, textos dos botões); arquivos de entrada (origem, nome, onde salvar); o que conferir na prévia; como saber que deu certo (mensagem/indicador esperado); erros possíveis e o que fazer; tempo aproximado.
- **C. Classificação de cada passo:** (1) leitura/seguro, pode o agente fazer sozinho; (2) grava em loja, exige prévia e meu OK; (3) depende de mim (login, captcha, exportar arquivo de outro site).
- **D. Dependências:** o que precisa estar aberto/ligado (painel em 127.0.0.1:8765, iniciar.bat, Tailscale, navegador logado em Gestor Z/iFood/99/Nuvemshop).
- **E. Horários sugeridos** e quanto tempo a rotina inteira leva.
- **F. Lacunas:** tudo que você não conseguiu confirmar ou que depende de decisão minha.
- **G. Verificação diária:** 5 a 8 checagens simples (ex.: datas de leitura, contagens, alertas) para o agente dizer "rotina OK" ou "precisa de mim".

Comece pelo item 1 (Dashboard). Descreva o que vê, depois vá para o próximo. Se precisar que eu baixe/exporte algum arquivo de outro site, me diga exatamente o que e onde clicar.
