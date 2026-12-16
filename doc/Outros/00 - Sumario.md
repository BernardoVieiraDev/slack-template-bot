# Outros: sumário das ideias

## Contexto

Ideias que não são do bot do Help Jira nem do bot de aprovações: o ITSM Assistant (tópicos 1 a 6), o Help Slack, a arquitetura conjunta dos bots, a wiki do time e as automações do Jira. Se esta pasta for dividida entre projetos, use a coluna Projeto.

## Instruções para a IA

Use esta pasta para conferir quais ideias já estão implementadas no projeto em que ela está.

1. Abra o arquivo do tópico e procure no código cada item de "Como saber se está implementado".
2. Marque só o que encontrar no código e escreva a evidência (arquivo e função). Não marque nada só porque um texto diz que está pronto. A exceção é a confirmação do dono do projeto, que deve ser citada na evidência.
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

| Nº | Tópico | Resumo | Projeto | Status | Atualizado em |
|---|---|---|---|---|---|
| 01 | [App de templates de mensagens](topicos/01%20-%20App%20de%20templates%20de%20mensagens.md) | App no Slack para cadastrar e reutilizar mensagens prontas, mais rápido do que escrever à mão (comando /t). | ITSM Assistant | Parcial | 15/12/2026 |
| 02 | [Notas de processo](topicos/02%20-%20Notas%20de%20processo.md) | Notas para lembrar o que fazer em cada processo, separadas das mensagens para copiar (comando /notas). | ITSM Assistant | Implementado | 15/12/2026 |
| 03 | [Snippets por tipo de demanda](topicos/03%20-%20Snippets%20por%20tipo%20de%20demanda.md) | Organizar os snippets do canal por tipo e subtipo, como Aprovações → GCT. | ITSM Assistant | Implementado | 15/12/2026 |
| 04 | [Três comandos separados](topicos/04%20-%20Tres%20comandos%20separados.md) | Separar snippets, notas e fluxos em três telas, cada uma com seu comando. | ITSM Assistant | Implementado | 15/12/2026 |
| 05 | [Melhorar a interface](topicos/05%20-%20Melhorar%20a%20interface.md) | Simplificar a interface, confusa pelo excesso de botões, antes de incluir funcionalidades novas. | ITSM Assistant | A verificar | 15/12/2026 |
| 06 | [Fluxos automáticos e remoção pendente](topicos/06%20-%20Fluxos%20automaticos%20e%20remocao%20pendente.md) | A automação de respostas de uma mensagem só foi feita (/fluxos). Uma nota sem data, no topo do arquivo, pede para tirá-la, porque o template já resolve. | ITSM Assistant | Parcial | 15/12/2026 |
| 07 | [Catálogo das mensagens do Help Slack](topicos/07%20-%20Catalogo%20das%20mensagens%20do%20Help%20Slack.md) | Montar o catálogo de mensagens do Help Slack, como no Help Jira, depois que o bot do Help Jira estiver funcionando bem. | Help Slack | A verificar | 15/12/2026 |
| 08 | [Arquitetura conjunta dos três bots](topicos/08%20-%20Arquitetura%20conjunta%20dos%20tres%20bots.md) | Pensar na melhor arquitetura para os bots do Help Jira, do Help Slack e de aprovações, facilitando o trabalho da equipe. | Help Jira, Help Slack e aprovações | A verificar | 15/12/2026 |
| 09 | [Wiki do time no Confluence](topicos/09%20-%20Wiki%20do%20time%20no%20Confluence.md) | Usar o Confluence como wiki do time e manter um lugar fixo para anotar o que incluir e o que melhorar. | Conhecimento do time | A verificar | 15/12/2026 |
| 10 | [LLM Wiki do Inter](topicos/10%20-%20LLM%20Wiki%20do%20Inter.md) | Entender como o LLM Wiki do Inter funciona e avaliar se o time precisa de um mais específico. | Conhecimento do time | A verificar | 15/12/2026 |
| 11 | [Aprovador vazio no Assets](topicos/11%20-%20Aprovador%20vazio%20no%20Assets.md) | Fazer a automação do Jira checar se o centro de custos tem aprovador antes de atribuir. Se estiver vazio, ela comenta no card marcando o solicitante. | Automações do Jira | A verificar | 15/12/2026 |
