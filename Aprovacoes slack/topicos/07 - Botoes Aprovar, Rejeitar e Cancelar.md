# 07 - Botões Aprovar, Rejeitar e Cancelar

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 07/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Três ações: aprovar, rejeitar com bloqueio de reenvio e cancelar sem bloqueio, para a pessoa ajustar e reenviar.

## Como saber se está implementado

- [ ] A mensagem tem os três botões
- [ ] Rejeitar impede reenviar a mesma solicitação
- [ ] Cancelar permite reenviar e avisa o usuário disso
- [ ] O estado bloqueado ou cancelado fica guardado

## Em aberto

- Como guardar o estado, já que a arquitetura prevê não ter banco próprio (tópico 3).
- O conceito inicial (tópico 1) previa só aprovar e restringir. Os três botões são a versão mais recente.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [01 - Conceito e fluxo do app](01%20-%20Conceito%20e%20fluxo%20do%20app.md)
- [03 - Arquitetura, persistência e contingência](03%20-%20Arquitetura%2C%20persistencia%20e%20contingencia.md)
- [11 - Avisar o usuário da decisão](11%20-%20Avisar%20o%20usuario%20da%20decisao.md)

## Texto original

**Origem:** `features docs/melhoria aprovacoes.md`

> 2. Três botões de ação
> - Aprovar: aprova a solicitação.
> - Rejeitar: recusa e bloqueia. O usuário não pode reenviar a mesma solicitação.
> - Cancelar: recusa sem bloquear. O usuário pode reenviar depois de ajustar o pedido (ex.: tirar permissões ou explicar melhor). Avise o usuário disso na notificação de cancelamento.

**Origem:** `features docs/melhoria aprovacoes.md`

> Pontos para você avaliar e me dizer:
>
> - Como guardar o estado de "bloqueado" vs "cancelado" para controlar o reenvio.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
