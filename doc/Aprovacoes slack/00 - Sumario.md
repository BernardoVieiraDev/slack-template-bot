# Bot de aprovações do Slack: sumário das ideias

## Contexto

Bot que recebe os pedidos de instalação de apps no Slack, classifica o risco das permissões e ajuda a equipe a aprovar ou negar. As ideias cobrem a regra automática, os botões, o modal, a conversa com o solicitante e os lembretes.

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

| Nº | Tópico | Resumo | Status | Atualizado em |
|---|---|---|---|---|
| 01 | [Conceito e fluxo do app](topicos/01%20-%20Conceito%20e%20fluxo%20do%20app.md) | App interno que substitui a aprovação nativa do Slack: analisa as permissões, aprova o que é de baixo risco e manda o resto para a equipe, registrando tudo no canal. | A verificar | 15/12/2026 |
| 02 | [Matriz de criticidade e aprovação automática](topicos/02%20-%20Matriz%20de%20criticidade%20e%20aprovacao%20automatica.md) | Classificar cada permissão em baixa, média ou alta. Só pedidos 100% de baixa criticidade são aprovados sozinhos. Falta confirmar qual é a regra atual. | A verificar | 15/12/2026 |
| 03 | [Arquitetura, persistência e contingência](topicos/03%20-%20Arquitetura%2C%20persistencia%20e%20contingencia.md) | Componentes técnicos, requisitos do Slack, fila de processamento sem banco próprio, redundância e plano para voltar ao fluxo nativo. | A verificar | 15/12/2026 |
| 04 | [Ativação e transição](topicos/04%20-%20Ativacao%20e%20transicao.md) | Passos para testar em sandbox, ativar em produção e recuperar as solicitações pendentes do fluxo nativo. | A verificar | 15/12/2026 |
| 05 | [Alerta para app com teste no nome](topicos/05%20-%20Alerta%20para%20app%20com%20teste%20no%20nome.md) | Alertar a equipe quando o nome do app tiver a palavra "teste". | A verificar | 15/12/2026 |
| 06 | [Descrição do usuário na mensagem](topicos/06%20-%20Descricao%20do%20usuario%20na%20mensagem.md) | A mensagem para os aprovadores mostra a descrição escrita pelo usuário junto com as permissões pedidas. | A verificar | 15/12/2026 |
| 07 | [Botões Aprovar, Rejeitar e Cancelar](topicos/07%20-%20Botoes%20Aprovar%2C%20Rejeitar%20e%20Cancelar.md) | Três ações: aprovar, rejeitar com bloqueio de reenvio e cancelar sem bloqueio, para a pessoa ajustar e reenviar. | A verificar | 15/12/2026 |
| 08 | [Modal Revisar permissões](topicos/08%20-%20Modal%20Revisar%20permissoes.md) | Modal com descrição, explicação de cada permissão, marcação do que está justificado e mensagem pronta só com o que falta. Inclui cores por nível de risco. | A verificar | 15/12/2026 |
| 09 | [Pedir detalhes ao solicitante](topicos/09%20-%20Pedir%20detalhes%20ao%20solicitante.md) | A equipe clica em um botão, e o bot manda um formulário com justificativa por permissão. O bot pergunta uma vez só; depois, o administrador conversa direto. | A verificar | 15/12/2026 |
| 10 | [Pedido automático de descrição](topicos/10%20-%20Pedido%20automatico%20de%20descricao.md) | Pedido sem descrição e com permissão de risco recebe o formulário sozinho, e o canal é avisado de que se aguarda o retorno. | A verificar | 15/12/2026 |
| 11 | [Avisar o usuário da decisão](topicos/11%20-%20Avisar%20o%20usuario%20da%20decisao.md) | O bot avisa o solicitante quando o app for aprovado. | A verificar | 15/12/2026 |
| 12 | [Lembretes em horários fixos](topicos/12%20-%20Lembretes%20em%20horarios%20fixos.md) | Em horários configuráveis, o bot informa quantas solicitações faltam, marca o time e abre a lista de pendências. | A verificar | 15/12/2026 |
| 13 | [Visual das mensagens no canal](topicos/13%20-%20Visual%20das%20mensagens%20no%20canal.md) | Agrupar as mensagens seguidas do bot e mostrar o texto inteiro, sem "Read more". | A verificar | 15/12/2026 |
| 14 | [Cursor analisando permissões](topicos/14%20-%20Cursor%20analisando%20permissoes.md) | Usar o Cursor no Slack com uma skill e um prompt padrão para ver se as permissões combinam com a descrição, respondendo na thread. | A verificar | 15/12/2026 |
