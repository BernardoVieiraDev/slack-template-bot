# 11 - Modos das ferramentas

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 09/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Cada ferramenta pode ficar em modo automático, semiautomático (pergunta ao time antes) ou desativado, configurado sem alterar o código.

## Como saber se está implementado

- [ ] Cada ferramenta tem os três modos
- [ ] O modo muda por uma interface, sem alterar o código
- [ ] A mudança vale em tempo real

## Evidência

Pista: a dúvida de 08/12 (desativar no código ou por fora) foi resolvida em 09/12: por fora, em uma interface.

## Tópicos relacionados

- [10 - Arquitetura de ferramentas](10%20-%20Arquitetura%20de%20ferramentas.md)
- [12 - Comandos no Slack em tempo real](12%20-%20Comandos%20no%20Slack%20em%20tempo%20real.md)
- [13 - Interface para editar payload e tópicos](13%20-%20Interface%20para%20editar%20payload%20e%20topicos.md)
- [15 - Canal de confirmação das automações](15%20-%20Canal%20de%20confirmacao%20das%20automacoes.md)

## Texto original

**Origem:** `help-jira/help-jira.md`

> • 08/12/2026 – Tornar algumas funcionalidades desativáveis, para desligar uma que estiver se comportando errado. Em aberto: desativar no código ou por fora (configuração), permitindo desligar em tempo real.
>
> • 09/12/2026 – Cada ferramenta com três modos: automático (identifica e já executa), semiautomático (identifica e pergunta ao time antes) e desativado. Os modos são configurados numa interface, sem alterar o código. Resolve o ponto em aberto de 08/12 sobre desativar por fora.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
