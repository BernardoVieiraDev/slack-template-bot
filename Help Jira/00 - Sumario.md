# Bot do Help Jira: sumário das ideias

## Contexto

Bot que responde dúvidas sobre Jira em um canal do Slack. As ideias vão da melhoria do classificador, sem depender de LLM por padrão, até um bot com ferramentas, automações do Jira, modos configuráveis e métricas.

## Instruções para a IA

Use esta pasta para conferir quais ideias já estão implementadas no projeto em que ela está.

1. Abra o arquivo do tópico e procure no código cada item de "Como saber se está implementado".
2. Marque só o que encontrar no código e escreva a evidência (arquivo e função). Não marque nada só porque um texto diz que está pronto.
3. Atualize primeiro o arquivo do tópico: status, última atualização, itens, evidência e uma linha no histórico.
4. Depois copie o status e a data para a tabela abaixo. Se houver diferença, vale o arquivo do tópico.
5. Não altere a seção "Texto original".
6. Ideia nova recebe o próximo número, um arquivo em `topicos/` e uma linha na tabela.
7. Itens em aberto são decisões do dono do projeto: pergunte antes de decidir.

## Status possíveis

| Status | Significado |
|---|---|
| A verificar | Ainda não foi conferido, ou depende de confirmação de uma pessoa |
| Não iniciado | Foi conferido e nada foi encontrado |
| Parcial | Só parte dos itens está pronta |
| Implementado | Todos os itens estão prontos, com evidência |
| Descartado | A ideia foi abandonada; o motivo está no histórico |

## Ideias

| Nº | Tópico | Resumo | Status | Atualizado em |
|---|---|---|---|---|
| 01 | [Motor de classificação](topicos/01%20-%20Motor%20de%20classificacao.md) | Trocar a soma simples de palavras por TF-IDF, bigramas e similaridade de cosseno, com um payload novo gerado das mensagens reais do canal. Meta: 90% de acerto sem LLM. | A verificar | 15/12/2026 |
| 02 | [Reconhecer o projeto citado](topicos/02%20-%20Reconhecer%20o%20projeto%20citado.md) | Identificar o projeto do Jira citado na mensagem e, se ele tiver um fluxo próprio, mudar a resposta. | A verificar | 15/12/2026 |
| 03 | [Pedir mensagens mais estruturadas](topicos/03%20-%20Pedir%20mensagens%20mais%20estruturadas.md) | Avaliar se o bot deve pedir dados que faltam, como o projeto do Jira, ou oferecer opções para a pessoa escolher. | A verificar | 15/12/2026 |
| 04 | [Sugerir 2 ou 3 tópicos quando errar](topicos/04%20-%20Sugerir%202%20ou%203%20topicos%20quando%20errar.md) | Se a pessoa disser que o tópico está errado, o bot oferece 2 ou 3 alternativas próximas. A meta é o tópico certo estar sempre entre elas. | A verificar | 15/12/2026 |
| 05 | [Avisar quando não souber responder](topicos/05%20-%20Avisar%20quando%20nao%20souber%20responder.md) | O bot marca com emoji a mensagem que não conseguiu responder e avisa, em um canal, quem atende o Help Jira. | A verificar | 15/12/2026 |
| 06 | [Auto-melhoria com mensagens não identificadas](topicos/06%20-%20Auto-melhoria%20com%20mensagens%20nao%20identificadas.md) | Mensagens não identificadas vão para um canal com opções de tópico. O responsável marca a certa, e o bot registra para melhorar depois. | A verificar | 15/12/2026 |
| 07 | [Tópicos novos](topicos/07%20-%20Topicos%20novos.md) | Criar e refinar tópicos a partir do material da Amandinha e preparar o bot para assuntos que ainda vão surgir, como um novo canal de SD. | A verificar | 15/12/2026 |
| 08 | [Tipos de resposta e caminho no portal](topicos/08%20-%20Tipos%20de%20resposta%20e%20caminho%20no%20portal.md) | Classificar os pedidos em tipos de resposta mais específicos. Exemplo: identificar o fluxo desejado e mandar o caminho para abrir o card no portal. | A verificar | 15/12/2026 |
| 09 | [Padrão das respostas](topicos/09%20-%20Padrao%20das%20respostas.md) | Definir as respostas prontas e as que faltam, com um nível de formalidade único para não parecer amador. | A verificar | 15/12/2026 |
| 10 | [Arquitetura de ferramentas](topicos/10%20-%20Arquitetura%20de%20ferramentas.md) | Organizar o bot em ferramentas (pasta tools), cada uma para um problema. O bot chama a certa ao identificar o tipo de pedido. | A verificar | 15/12/2026 |
| 11 | [Modos das ferramentas](topicos/11%20-%20Modos%20das%20ferramentas.md) | Cada ferramenta pode ficar em modo automático, semiautomático (pergunta ao time antes) ou desativado, configurado sem alterar o código. | A verificar | 15/12/2026 |
| 12 | [Comandos no Slack em tempo real](topicos/12%20-%20Comandos%20no%20Slack%20em%20tempo%20real.md) | Desligar o bot no canal e mudar opções, automações e o funcionamento das aprovações por comandos no Slack, sem tirar o bot do ar. | A verificar | 15/12/2026 |
| 13 | [Interface para editar payload e tópicos](topicos/13%20-%20Interface%20para%20editar%20payload%20e%20topicos.md) | Editar o payload e incluir tópicos pela mesma interface que configura as ferramentas. | A verificar | 15/12/2026 |
| 14 | [Automações do Jira como ferramentas](topicos/14%20-%20Automacoes%20do%20Jira%20como%20ferramentas.md) | O bot aciona automações do Jira como ferramentas, cadastradas por formulário ou configuração. Antes, mapear quais tópicos permitem automação. | A verificar | 15/12/2026 |
| 15 | [Canal de confirmação das automações](topicos/15%20-%20Canal%20de%20confirmacao%20das%20automacoes.md) | Na dúvida sobre acionar uma automação, o bot manda o pedido a um canal com botões de aprovar ou negar. | A verificar | 15/12/2026 |
| 16 | [Cards parados de outro Solution Group](topicos/16%20-%20Cards%20parados%20de%20outro%20Solution%20Group.md) | Reconhecer cards de outro grupo que chegaram ao canal por engano, descobrir o Solution Group e informar quem atende. | A verificar | 15/12/2026 |
| 17 | [Uso restrito de LLM](topicos/17%20-%20Uso%20restrito%20de%20LLM.md) | A LLM não lê tudo por padrão: só entra automaticamente em tipos específicos de pedido. | A verificar | 15/12/2026 |
| 18 | [MVP pessoal com Ollama](topicos/18%20-%20MVP%20pessoal%20com%20Ollama.md) | Testar ferramentas, modos e LLM em um MVP no Slack e no Jira pessoais, usando Ollama. | A verificar | 15/12/2026 |
| 19 | [Relatórios mensais e métricas](topicos/19%20-%20Relatorios%20mensais%20e%20metricas.md) | Gerar relatório mensal de erros, acertos e tipos de mensagem, e medir quantas são resolvidas sozinhas, só facilitadas ou ainda dependem de alguém. | A verificar | 15/12/2026 |
| 20 | [Documentação do bot](topicos/20%20-%20Documentacao%20do%20bot.md) | Documentar o funcionamento, as ferramentas, os tópicos mapeados e o código. | A verificar | 15/12/2026 |
| 21 | [Pesquisa de projetos parecidos no GitHub](topicos/21%20-%20Pesquisa%20de%20projetos%20parecidos%20no%20GitHub.md) | Procurar projetos que resolveram problema parecido com o dos bots do Help Jira e do Help Slack. | A verificar | 15/12/2026 |
| 22 | [Automação das aprovações por projeto](topicos/22%20-%20Automacao%20das%20aprovacoes%20por%20projeto.md) | Explicar como funcionam as aprovações em cada projeto e levantar o que dá para automatizar ou, se não der, facilitar. | A verificar | 15/12/2026 |
| 23 | [Aprovador vazio no Assets](topicos/23%20-%20Aprovador%20vazio%20no%20Assets.md) | Fazer a automação do Jira checar se o centro de custos tem aprovador antes de atribuir. Se estiver vazio, ela comenta no card marcando o solicitante. | A verificar | 15/12/2026 |
