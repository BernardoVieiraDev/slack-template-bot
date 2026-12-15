# 03 - Arquitetura, persistência e contingência

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 01/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Componentes técnicos, requisitos do Slack, fila de processamento sem banco próprio, redundância e plano para voltar ao fluxo nativo.

## Como saber se está implementado

- [ ] Os escopos admin.apps:read e admin.apps:write e o evento app_requested estão configurados
- [ ] Aprovação e restrição usam admin.apps.approve e admin.apps.restrict
- [ ] Solicitações não se perdem se o backend reiniciar
- [ ] Eventos duplicados não são processados duas vezes
- [ ] Há monitoramento e redundância
- [ ] O procedimento para voltar ao fluxo nativo está escrito

## Em aberto

- Tecnologia da fila de processamento.
- Quantidade de instâncias, hospedagem e monitoramento.
- Responsáveis pela reversão ao fluxo nativo.
- Se a Audit Logs API será usada.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [01 - Conceito e fluxo do app](01%20-%20Conceito%20e%20fluxo%20do%20app.md)
- [04 - Ativação e transição](04%20-%20Ativacao%20e%20transicao.md)
- [07 - Botões Aprovar, Rejeitar e Cancelar](07%20-%20Botoes%20Aprovar%2C%20Rejeitar%20e%20Cancelar.md)

## Texto original

**Origem:** `features docs/aprovacoes-slack.md`

> ## **PARTE III – PARTE TÉCNICA**
>
> ### **7. Arquitetura**
>
> |Componente|Responsabilidade|
> |---|---|
> |Slack App Management API|Receber e gerenciar solicitações de aplicativos.|
> |Events API / Socket Mode|Receber o evento `app_requested`.|
> |Backend Python (FastAPI)|Processar e coordenar as solicitações.|
> |Motor de classificação|Avaliar os scopes conforme a matriz de criticidade.|
> |Slack Bot|Publicar mensagens personalizadas e receber as decisões.|
> |Slack Admin API|Executar aprovações e restrições.|
>
> **Operações principais:**
>
> - `app_requested`: recebimento de uma nova solicitação.
> - `admin.apps.approve`: aprovação do aplicativo.
> - `admin.apps.restrict`: restrição do aplicativo.
> - `admin.apps.requests.list`: consulta de pendências (usada na transição).
>
> ### **8. Requisitos para substituir o fluxo nativo**
>
> Não basta criar o aplicativo. A substituição só é ativada quando todas as condições abaixo são cumpridas:
>
> |Requisito|Finalidade|
> |---|---|
> |`admin.apps:read`|Consultar solicitações e assinar o evento `app_requested`.|
> |`admin.apps:write`|Aprovar e restringir aplicativos.|
> |Assinatura de `app_requested`|Fazer o aplicativo receber as solicitações.|
> |Instalação organizacional|Feita no nível Enterprise por um Org Admin ou Org Owner.|
>
> Cumpridos os requisitos, o Slack ativa automaticamente o gerenciamento nos workspaces da organização e encaminha as solicitações ao aplicativo.
>
> ### **9. Persistência**
>
> O desenvolvimento será feito **sem banco de dados próprio**. As funções ficam divididas assim:
>
> - **Canal do Slack:** registro histórico e visual das solicitações e decisões.
> - **Fila de processamento:** garante que solicitações recebidas não se percam se o backend reiniciar ou ficar indisponível (formato em análise, ver Parte IV).
>
> ### **10. Disponibilidade e contingência**
>
> Como o aplicativo substitui o fluxo nativo, sua disponibilidade é fundamental. Pontos previstos:
>
> - Redundância do backend (duas ou mais instâncias).
> - Monitoramento contínuo.
> - Proteção contra processamento duplicado de eventos.
> - Procedimento de recuperação para restaurar o fluxo nativo em caso de falha grave.
>
> **Importante:** os dois mecanismos de aprovação não funcionam simultaneamente como alternativas independentes. A recuperação exige reverter a configuração de gerenciamento do aplicativo.

**Origem:** `features docs/aprovacoes-slack.md`

> |Tema|Ponto a definir|
> |---|---|
> |Persistência|Formato e tecnologia da fila de processamento, já que não haverá banco relacional.|
> |Redundância|Quantidade de instâncias, ambiente de hospedagem e mecanismo de monitoramento.|
> |Contingência|Procedimento detalhado e responsáveis pela reversão ao fluxo nativo.|
> |Auditoria|Se a Audit Logs API será usada de forma complementar ao canal.|

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
