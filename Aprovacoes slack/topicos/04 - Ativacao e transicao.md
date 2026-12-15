# 04 - Ativação e transição

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 01/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Passos para testar em sandbox, ativar em produção e recuperar as solicitações pendentes do fluxo nativo.

## Como saber se está implementado

- [ ] O app foi testado em sandbox
- [ ] O app foi instalado no nível Enterprise por um Org Admin ou Org Owner
- [ ] As pendências foram recuperadas com admin.apps.requests.list
- [ ] A chegada dos novos pedidos foi conferida

## Em aberto

- Data, janela e responsáveis pela ativação.
- O que fazer com o histórico anterior, que não é transferido.
- Confirmar o plano Enterprise Grid ou Enterprise+.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [03 - Arquitetura, persistência e contingência](03%20-%20Arquitetura%2C%20persistencia%20e%20contingencia.md)

## Texto original

**Origem:** `features docs/aprovacoes-slack.md`

> ### **6. Ativação e transição**
>
> A ativação precisa ser planejada, mas não feita às pressas. Ordem prevista:
>
> 1. **Desenvolver e testar em sandbox:** recebimento de solicitações, classificação, publicação no canal, botões e aprovação via API.
> 2. **Preparar a produção:** backend funcionando, persistência de processamento, monitoramento e acesso ao canal.
> 3. **Planejar a ativação com o administrador:** autorizar o aplicativo no nível Enterprise e ativar o gerenciamento personalizado.
> 4. **Recuperar pendências:** consultar `admin.apps.requests.list` e registrar no canal todas as solicitações aguardando decisão.
> 5. **Conferir a transição:** verificar se as pendentes foram registradas e se os novos pedidos estão chegando.
>
> **Particularidade:** `admin.apps.requests.list` retorna apenas solicitações pendentes. O histórico de pedidos já aprovados ou restringidos não é transferido para o novo canal.

**Origem:** `features docs/aprovacoes-slack.md`

> |Tema|Ponto a definir|
> |---|---|
> |Ativação|Data, janela e responsáveis (Org Admin/Org Owner) pela instalação organizacional.|
> |Histórico anterior|O que fazer com o histórico de solicitações anteriores à ativação, que não será transferido.|
> |Licenciamento|Confirmação do plano Enterprise Grid/Enterprise+ na organização.|

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
