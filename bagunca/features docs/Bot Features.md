Tirar a questão de fluxo pq se é so uma mensagem o template resolve e fica uma funcionalidade muita preguiçosa


Acho que ja esta feito:


### 27/11/2026 — ITSM Assistant: app de templates de mensagens no Slack

**Projeto:** Automatização de processos ITSM (longo prazo)

App em Python dentro do Slack para cadastrar e reutilizar mensagens prontas de ITSM, sem criar um bot para cada necessidade. Requisito principal: usar um template precisa ser mais rápido do que escrever a mensagem à mão.

- Templates cadastrados sem mexer no código, organizados por processo ou finalidade.
- Parâmetros manuais, de seleção, automáticos (saudação por horário, data) e condicionais.
- Validação de campos obrigatórios e formatos (links, cards do Jira) e pré-visualização antes do envio.
- Agilidade: busca, favoritos, recentes, autocompletar, valores padrão e botões.
- Stack considerada: Python, Slack Bolt, PostgreSQL, Docker e Socket Mode (FastAPI opcional).
- Futuro: integração com Jira, compartilhamento entre equipes, histórico e permissões.



### 29/11/2026 — ITSM Assistant: melhorar o design depois

**Projeto:** Automatização de processos ITSM (longo prazo)

O design atual já está confuso. Melhorar a interface numa etapa seguinte.

### 29/11/2026 — ITSM Assistant: lembretes de processo, além dos snippets

**Projeto:** Automatização de processos ITSM (longo prazo)

Nos snippets de um canal (por exemplo, Help Jira), alguns itens não são mensagens para copiar e colar, e sim notas para lembrar o que fazer, como o processo de aprovações. O app teria dois tipos: snippet e lembrete. Ponto em aberto: encaixar os lembretes sem deixar o design ainda mais confuso.

### 29/11/2026 — ITSM Assistant: a UI precisa melhorar antes das novas funcionalidades

**Projeto:** Automatização de processos ITSM (longo prazo)

A interface já está confusa pela quantidade de botões, e isso está travando as ideias de funcionalidades novas. Melhorar a UI passa a ser condição para adicionar o que vem a seguir.

### 29/11/2026 — ITSM Assistant: snippets do canal organizados por tipo de demanda

**Projeto:** Automatização de processos ITSM (longo prazo)

Um canal como o Help Jira recebe vários tipos de demanda, cada um com respostas diferentes. Separar os snippets por tipo e subtipo para a pessoa ir selecionando: por exemplo, Aprovações → GCT, banco de dados etc.


### 29/11/2026 — Bot do Help Jira: reconhecer de qual projeto a mensagem fala

**Projeto:** Automatização de processos ITSM (longo prazo)

Avaliar mudar o algoritmo para identificar o projeto do Jira citado na mensagem. Algumas aprovações e cards seguem um fluxo próprio por projeto: se a mensagem citar um projeto que muda a resposta, o bot verifica se ela se encaixa num desses fluxos.

### 29/11/2026 — ITSM Assistant: três funções em comandos separados

**Projeto:** Automatização de processos ITSM (longo prazo)

Em vez de juntar tudo numa tela só, separar em três telas, cada uma com seu comando: snippets (já pronto), notas para lembrar quem usa o canal dos fluxos, e automação de fluxos que são só uma resposta. Ponto em aberto: as pessoas podem não decorar três comandos.


### 29/11/2026 — ITSM Assistant: automatizar fluxos de uma resposta só, como o primeiro acesso ao XWiki

**Projeto:** Automatização de processos ITSM (longo prazo)

Alguns fluxos se resolvem com uma única mensagem e dão para automatizar. Exemplo: no primeiro acesso ao XWiki, a resposta é sempre a mesma mensagem.