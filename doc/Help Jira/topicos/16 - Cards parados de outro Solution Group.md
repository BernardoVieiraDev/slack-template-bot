# 16 - Cards parados de outro Solution Group

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 08/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Reconhecer cards de outro grupo que chegaram ao canal por engano, descobrir o Solution Group e informar quem atende.

## Como saber se está implementado

- [ ] O bot identifica um card parado que é de outro grupo
- [ ] O bot consulta os usuários do Solution Group
- [ ] A resposta passa por um canal privado antes de ser enviada

## Em aberto

- Avaliar a viabilidade.
- A nota de 08/12 pede revisão em canal privado; a de 09/12 fala em o bot chamar a ferramenta sozinho. Os modos do tópico 11 podem conciliar as duas.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [10 - Arquitetura de ferramentas](10%20-%20Arquitetura%20de%20ferramentas.md)
- [11 - Modos das ferramentas](11%20-%20Modos%20das%20ferramentas.md)

## Texto original

**Origem:** `help-jira/help-jira.md`

> ### 08/12/2026 — Bot do Help Jira: resposta para cards parados de outro Solution Group
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Melhorar o bot do Help Jira para um tipo de resposta específico: cards que chegam no canal mas não são do time, porque estão parados esperando alguém de outro Solution Group atender. O bot identifica que é um card parado de outro grupo, busca os usuários desse Solution Group e prepara a resposta.
>
> - Como o tema é delicado, a resposta vai primeiro para um canal privado, perguntando se está certa e pode ser enviada.
> - Avaliar a viabilidade.
>
> • 08/12/2026 – Montar o bot com uma arquitetura de ferramentas (tools), para suportar funcionalidades mais complexas. Exemplo: identificar que um card está parado e é de um projeto sem relação com o time, descobrir o solution group e mandar os nomes dos responsáveis para ajudar a pessoa.
>
> • 09/12/2026 – Ferramentas como pasta tools no código, cada uma resolvendo um problema diferente; o bot chama a ferramenta sozinho quando identifica o tipo de solicitação. Exemplo: card de outro grupo (ex.: GBD) parado e enviado ao Help Jira por engano → o bot consulta o Solution Group e informa quem atende.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
