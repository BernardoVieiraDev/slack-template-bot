# 02 - Matriz de criticidade e aprovação automática

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 01/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Classificar cada permissão em baixa, média ou alta. Só pedidos 100% de baixa criticidade são aprovados sozinhos. Falta confirmar qual é a regra atual.

## Como saber se está implementado

- [ ] A regra atual de aprovação automática foi levantada e documentada
- [ ] Cada permissão tem criticidade e descrição em português
- [ ] Só pedidos com todas as permissões baixas são aprovados sozinhos
- [ ] Permissão desconhecida exige revisão humana

## Em aberto

- Como atualizar a matriz quando surgirem permissões novas.
- Criticidade alta: só avaliação obrigatória ou bloqueio automático em algum caso.
- Se haverá aprovação parcial de permissões opcionais.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [01 - Conceito e fluxo do app](01%20-%20Conceito%20e%20fluxo%20do%20app.md)
- [05 - Alerta para app com teste no nome](05%20-%20Alerta%20para%20app%20com%20teste%20no%20nome.md)
- [08 - Modal Revisar permissões](08%20-%20Modal%20Revisar%20permissoes.md)
- [10 - Pedido automático de descrição](10%20-%20Pedido%20automatico%20de%20descricao.md)

## Texto original

**Origem:** `features docs/aprovacoes-slack.md`

> ### **2. Classificação por criticidade**
>
> O sistema terá uma matriz de criticidade com três categorias:
>
> |Criticidade|Comportamento|
> |---|---|
> |Baixa|Aprovação automática, sem intervenção humana.|
> |Média|Encaminhamento para avaliação da equipe.|
> |Alta|Avaliação obrigatória antes de qualquer aprovação.|
>
> **Regras de decisão:**
>
> - Todas as permissões de baixa criticidade → aprovação automática.
> - Ao menos uma permissão de média ou alta criticidade → avaliação humana.
> - Permissão desconhecida ou ainda não classificada → também exige revisão.

**Origem:** `features docs/aprovacoes-slack.md`

> |Tema|Ponto a definir|
> |---|---|
> |Matriz de criticidade|Classificação de cada scope nas três faixas e a descrição funcional em português.|
> |Scopes desconhecidos|Como serão tratados e como a matriz será atualizada ao surgirem novos scopes.|
> |Criticidade alta|Se o fluxo será apenas avaliação obrigatória ou se haverá bloqueio automático (`restrict`) em algum caso.|
> |Permissões opcionais|Se haverá aprovação parcial de scopes (`bot_scopes` e `user_scopes`) quando a aplicação pedir permissões opcionais excessivas.|

**Origem:** `aprovacoes/regra_automatica .md`

> Ver qual a atual regra de aprovação automática

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
