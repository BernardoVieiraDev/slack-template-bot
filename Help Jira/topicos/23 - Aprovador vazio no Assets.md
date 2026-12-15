# 23 - Aprovador vazio no Assets

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 01/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Fazer a automação do Jira checar se o centro de custos tem aprovador antes de atribuir. Se estiver vazio, ela comenta no card marcando o solicitante.

## Como saber se está implementado

- [ ] A sugestão foi conversada com a responsável (Amanda) e o card foi aberto
- [ ] As automações (GCT, GBD) checam se o aprovador está preenchido
- [ ] Com o campo vazio, a automação comenta marcando requester ou reporter

## Evidência

Pista: esta mudança é feita nas regras de automação do Jira, então pode não aparecer no código do bot.

## Tópicos relacionados

- [22 - Automação das aprovações por projeto](22%20-%20Automacao%20das%20aprovacoes%20por%20projeto.md)

## Texto original

**Origem:** `features_2/automacao de aprovacao.md`

> ### 01/12/2026 — Automações com aprovador automático: verificar o campo antes de usar
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Ver com a Amanda se posso abrir um card com esta sugestão. Em fluxos como GCT e GBD, a atribuição automática do aprovador falha quando o centro de custos no Assets está sem aprovador preenchido. O erro só aparece no log, a automação falha em silêncio e o caso acaba no Help Jira.
>
> - Sugestão: editar a automação para checar se o campo de aprovador está preenchido. Se estiver vazio, ela comenta no card marcando o requester (ou reporter) para ir atrás do responsável.
> - Ganho: esses casos param de chegar no Help Jira.
> - Argumento: é um erro da automação, não só do Assets. Assim como no código, é preciso checar se um valor pode vir vazio antes de usá-lo.

**Origem:** `features docs/automacoes de aprovador.md`

> 01/12/2026 — Automações com aprovador automático: verificar o campo antes de usar
> Projeto: Automatização de processos ITSM (longo prazo)
> Ver com alguem se posso abrir um card com esta sugestão. Em fluxos como (exemplo) GCT, a atribuição automática do aprovador falha quando o centro de custos no Assets está sem aprovador preenchido. O erro só aparece no log, a automação falha em silêncio e o caso acaba no Help Jira.
> • Sugestão: editar a automação para checar se o campo de aprovador está preenchido. Se estiver vazio, ela comenta no card marcando o requester (ou reporter) para ir atrás do responsável.
> • Ganho: esses casos param de chegar no Help Jira.
> • Argumento: é um erro da automação, não só do Assets. Assim como no código, é preciso checar se um valor pode vir vazio antes de usá-lo.
>
>
>
> > Oi! Tudo bem?
> > Queria ver com você se posso abrir um card de melhoria para as automações de atribuição automática de aprovador (nos fluxos de GCT, GBD, etc.).
> > Hoje, quando um Centro de Custo está sem o aprovador preenchido no Assets, a automação tenta ler esse campo vazio, gera erro no log e acaba falhando de forma silenciosa — o que faz o problema cair no Help Jira para investigarmos.
> > A ideia seria ajustar essas automações para validarem se o campo de aprovador está preenchido antes de seguir (como fazemos em código para evitar erro de valor nulo). Caso esteja vazio, a própria automação comentaria no chamado marcando o *requester*/*reporter* para acionar o responsável pelo cadastro no Assets. Isso evitaria falhas silenciosas e reduziria esses chamados recorrentes no Help Jira.
> > Faz sentido eu criar esse card para priorizarmos?
>
> ---
>
> ### Sugestão de texto para o Card (caso ela aprove)
>
> **Título:** Validação de campo nulo nas automações de atribuição de aprovador (Assets)
>
> **Descrição:**
>
> * **Contexto / Problema:** Nas automações de atribuição automática de aprovador (ex.: fluxos GCT, GBD), quando o Centro de Custo selecionado não possui um aprovador cadastrado no Assets, a regra tenta atribuir um valor nulo/vazio. Isso gera erro na execução (falha silenciosa no log) e resulta em chamados recorrentes no Help Jira para investigação.
> * **Proposta de Solução:** Adicionar uma condição de verificação (*If/Else*) nas automações antes da etapa de atribuição para checar se o campo de aprovador do Assets está preenchido:
> * **Se preenchido:** Segue o fluxo normal de atribuição.
> * **Se vazio (nulo):** Adiciona um comentário automático no ticket marcando o *Reporter*/*Requester* e orientando-o a solicitar o preenchimento do aprovador no respectivo Centro de Custo junto ao responsável.
>
>
> * **Benefícios:** Tratamento adequado de exceção (evitando falhas silenciosas na automação), maior autonomia para o solicitante resolver a pendência de cadastro e redução de tickets de suporte no Help Jira.
>
> Se quiser que eu ajuste o tom da mensagem (mais curto ou mais informal) ou envie diretamente, é só avisar!

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
