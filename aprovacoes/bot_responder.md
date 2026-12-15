### 08/12/2026 — Bot de aprovações: botão para o bot pedir mais detalhes ao solicitante

**Projeto:** Automatização de processos ITSM (longo prazo)

No canal de aprovações há pedidos com muitas permissões altas e médias e quase nenhuma descrição. Ideia: a equipe clica num botão no pedido, o bot pergunta ao solicitante o que falta, ele responde num formulário e a resposta volta para a equipe, que aprova ou nega.

- Junto com isso, pensar na melhor arquitetura para os bots do Help Jira, do Help Slack e de aprovações, para facilitar o trabalho da equipe.

### 08/12/2026 — Bot de aprovações: o bot pede detalhes uma vez só

**Projeto:** Automatização de processos ITSM (longo prazo)

O bot pedir informação não atrapalha. Atrapalha quando a equipe não aceita a justificativa e manda o bot perguntar de novo: a pessoa percebe que o administrador está usando o bot em vez de conversar. Regra: o bot pergunta uma vez; se a resposta não bastar, o administrador conversa direto com a pessoa. O próprio bot sugere isso em vez de mandar outra pergunta.

### 08/12/2026 — Bot de aprovações: formulário com justificativa por permissão

**Projeto:** Automatização de processos ITSM (longo prazo)

No formulário, o solicitante explica por que precisa de cada permissão e escreve um comentário a mais sobre como vai usar o app. Com isso a equipe já aprova ou nega; se for negar, conversa com a pessoa de uma vez.

### 08/12/2026 — Bot de aprovações: pedido automático quando há permissão de risco sem descrição

**Projeto:** Automatização de processos ITSM (longo prazo)

Se o pedido vier sem descrição e com permissões de risco, o bot manda o formulário sozinho, sem a equipe clicar. Quando o bot cobra, a equipe fica mais tranquila e economiza tempo.

- Em aberto: disparar a partir do risco médio ou só a partir do alto.
- No canal, o bot avisa que mandou a mensagem automaticamente e que está aguardando o retorno do usuário.

### 08/12/2026 — Bot de aprovações: avisar o usuário quando o app for aprovado

**Projeto:** Automatização de processos ITSM (longo prazo)

Quando a aprovação passar pelo bot, ele mesmo avisa o solicitante. Em aberto: o que o usuário já vê na tela dele ao pedir e se o Slack já manda alguma mensagem quando o app é aprovado.

App de aprovações
• 10/12/2026 – Usar o Cursor no Slack (Cloud Agents) com uma skill que analisa se os escopos de uma solicitação fazem sentido com a descrição, respondendo na thread. Onde fica a skill (em aberto): num repositório próprio que funciona como skill ou numa pasta de skills dentro do repositório do app de aprovações, que o Cursor lê. Quando analisa (em aberto): automaticamente assim que a solicitação chega no canal, ou só quando alguém pede depois.
• 10/12/2026 – Bot de aprovações: as mensagens no canal chegam separadas umas das outras (a foto de perfil aparece de novo em cada uma). Em aberto: ver se dá para elas aparecerem agrupadas.
• 10/12/2026 – Bot de aprovações: mostrar a mensagem inteira de uma vez, sem o botão "Read more" que aparece porque a mensagem é muito grande. Em aberto: ver se é possível.
• 10/12/2026 – Bot de aprovações: no modal, usar as barras laterais coloridas por nível, como já acontece na mensagem (verde para tranquila, amarela, vermelha). Em aberto: ver se é possível.