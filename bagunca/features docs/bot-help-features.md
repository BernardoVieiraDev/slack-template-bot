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
