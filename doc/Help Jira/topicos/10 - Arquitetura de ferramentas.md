# 10 - Arquitetura de ferramentas

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 08/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Organizar o bot em ferramentas (pasta tools), cada uma para um problema. O bot chama a certa ao identificar o tipo de pedido.

## Como saber se está implementado

- [ ] Existe uma pasta de ferramentas, com uma responsabilidade por ferramenta
- [ ] O bot escolhe e chama a ferramenta sozinho
- [ ] Dá para incluir uma ferramenta sem mexer no núcleo

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [11 - Modos das ferramentas](11%20-%20Modos%20das%20ferramentas.md)
- [14 - Automações do Jira como ferramentas](14%20-%20Automacoes%20do%20Jira%20como%20ferramentas.md)
- [16 - Cards parados de outro Solution Group](16%20-%20Cards%20parados%20de%20outro%20Solution%20Group.md)

## Texto original

**Origem:** `help-jira/help-jira.md`

> • 08/12/2026 – Montar o bot com uma arquitetura de ferramentas (tools), para suportar funcionalidades mais complexas. Exemplo: identificar que um card está parado e é de um projeto sem relação com o time, descobrir o solution group e mandar os nomes dos responsáveis para ajudar a pessoa.
>
> • 09/12/2026 – Ferramentas como pasta tools no código, cada uma resolvendo um problema diferente; o bot chama a ferramenta sozinho quando identifica o tipo de solicitação. Exemplo: card de outro grupo (ex.: GBD) parado e enviado ao Help Jira por engano → o bot consulta o Solution Group e informa quem atende.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
