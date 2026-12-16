### 01/12/2026 — Automações com aprovador automático: verificar o campo antes de usar

**Projeto:** Automatização de processos ITSM (longo prazo)

Ver com a Amanda se posso abrir um card com esta sugestão. Em fluxos como GCT e GBD, a atribuição automática do aprovador falha quando o centro de custos no Assets está sem aprovador preenchido. O erro só aparece no log, a automação falha em silêncio e o caso acaba no Help Jira.

- Sugestão: editar a automação para checar se o campo de aprovador está preenchido. Se estiver vazio, ela comenta no card marcando o requester (ou reporter) para ir atrás do responsável.
- Ganho: esses casos param de chegar no Help Jira.
- Argumento: é um erro da automação, não só do Assets. Assim como no código, é preciso checar se um valor pode vir vazio antes de usá-lo.
