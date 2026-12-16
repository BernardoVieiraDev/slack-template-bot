### 27/11/2026 — Bot de suporte Jira no Slack: melhorar a classificação de tópicos

**Projeto:** Automatização de processos ITSM (longo prazo)

Evoluir o bot beta para um microsserviço leve (< 10 ms, ~40–80 MB de RAM), sem IA generativa. Hoje ele limpa o texto e soma pontos por palavras contra um JSON de tópicos; falha com palavras genéricas, erros de digitação e frases que dependem do contexto.

- Dúvida central: como ganhar precisão usando o JSON de exemplos atual, sem LLM.
- Caminho recomendado: TF-IDF + bigramas + similaridade de cosseno como motor; stemming + RapidFuzz contra erros de digitação; nota de corte com botões no Slack nos casos ambíguos (os cliques viram novos exemplos).
- Para depois: classificador supervisionado (SVM ou Naive Bayes) quando houver histórico rotulado.
- Descartado: embeddings locais, por exigirem 600 MB a 1,5 GB de RAM.

### 28/11/2026 — Catálogo das mensagens do Help Slack

**Projeto:** Automatização de processos ITSM (longo prazo)

Depois de definir uma estrutura melhor para o bot do Help Jira e confirmar que ele funciona, montar o catálogo de todas as mensagens do Help Slack, do mesmo jeito que foi feito para o Help Jira.

### 28/11/2026 — Bot do Help Jira: pedir mensagens mais estruturadas

**Projeto:** Automatização de processos ITSM (longo prazo)

Avaliar se o bot deve pedir que a pessoa estruture melhor a mensagem. Por exemplo: informar o projeto do Jira quando o pedido envolver um projeto, ou escolher uma das opções disponíveis, inclusive em assuntos de aprovador.


### 29/11/2026 — Bots do Help Jira e do Help Slack: buscar no GitHub quem resolveu problema parecido

**Projeto:** Automatização de processos ITSM (longo prazo)

Procurar no GitHub projetos que enfrentaram um problema parecido com o dos bots do Help Jira e do Help Slack, para ver como resolveram.

### 08/12/2026 — Bot do Help Jira: resposta para cards parados de outro Solution Group

**Projeto:** Automatização de processos ITSM (longo prazo)

Melhorar o bot do Help Jira para um tipo de resposta específico: cards que chegam no canal mas não são do time, porque estão parados esperando alguém de outro Solution Group atender. O bot identifica que é um card parado de outro grupo, busca os usuários desse Solution Group e prepara a resposta.

- Como o tema é delicado, a resposta vai primeiro para um canal privado, perguntando se está certa e pode ser enviada.
- Avaliar a viabilidade.




• 08/12/2026 – Montar o bot com uma arquitetura de ferramentas (tools), para suportar funcionalidades mais complexas. Exemplo: identificar que um card está parado e é de um projeto sem relação com o time, descobrir o solution group e mandar os nomes dos responsáveis para ajudar a pessoa.
• 08/12/2026 – Tornar algumas funcionalidades desativáveis, para desligar uma que estiver se comportando errado. Em aberto: desativar no código ou por fora (configuração), permitindo desligar em tempo real.
• 08/12/2026 – Documentar bastante o bot: como funciona, as ferramentas, para quais tópicos está mapeado e o código. Ver também o tópico Skill e agente de documentação.
• 09/12/2026 – Ferramentas como pasta tools no código, cada uma resolvendo um problema diferente; o bot chama a ferramenta sozinho quando identifica o tipo de solicitação. Exemplo: card de outro grupo (ex.: GBD) parado e enviado ao Help Jira por engano → o bot consulta o Solution Group e informa quem atende.
• 09/12/2026 – Cada ferramenta com três modos: automático (identifica e já executa), semiautomático (identifica e pergunta ao time antes) e desativado. Os modos são configurados numa interface, sem alterar o código. Resolve o ponto em aberto de 08/12 sobre desativar por fora.
• 09/12/2026 – Editar também o payload e os tópicos pela mesma interface, para adicionar tópicos sem mexer no código.
• 09/12/2026 – O bot poder acionar automações do Jira como ferramentas. Novas automações são cadastradas por formulário ou configuração, sem alterar o código. Em aberto: como fazer essa personalização.
• 09/12/2026 – Canal de aprovação: quando o bot não tem certeza se deve acionar uma automação, manda a solicitação num canal com botões de aprovar ou negar, como na aprovação de apps.
• 09/12/2026 – Auto-melhoria: mensagens que o bot não identifica vão para um canal com as opções de tópico que ele deveria ter escolhido; eu marco a certa e ele registra num .md ou documentação, para depois melhorar o código ou criar tópicos novos.
• 09/12/2026 – LLM não ler tudo por padrão: só ser usada automaticamente em tipos específicos de solicitação. Em aberto: a LLM responde em texto livre ou escolhe entre opções.
• 09/12/2026 – Fazer um MVP no meu Slack e no meu Jira pessoais, usando Ollama, para testar ferramentas, modos e LLM.
• 09/12/2026 – Refinar tópicos novos a partir do que a Amandinha mandou, usando a IA para extrair palavras-chave e montar o payload e o algoritmo de identificação. Também mapear situações comuns que pedem ferramentas ou automações.
• 10/12/2026 – Classificar as solicitações em tipos de resposta mais específicos. Exemplo: no tipo "caminho para abrir um card no portal", o bot identifica qual fluxo a pessoa quer e manda o caminho para abrir. Novos fluxos podem ser adicionados de forma personalizada, sem editar o código. Em aberto: analisar se é viável.