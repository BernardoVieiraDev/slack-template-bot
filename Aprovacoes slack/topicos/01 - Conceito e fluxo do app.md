# 01 - Conceito e fluxo do app

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 01/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

App interno que substitui a aprovação nativa do Slack: analisa as permissões, aprova o que é de baixo risco e manda o resto para a equipe, registrando tudo no canal.

## Como saber se está implementado

- [ ] O app recebe as solicitações no lugar do fluxo nativo
- [ ] Baixo risco é aprovado sozinho, e o resto vai para a equipe
- [ ] Toda solicitação fica registrada no canal, inclusive as automáticas
- [ ] O registro tem identificador, app, solicitante, permissões classificadas, decisão e horário
- [ ] A mensagem é atualizada depois da decisão

## Em aberto

- Quem participa do canal e quem pode aprovar ou restringir.
- Se o app abrirá chamados em uma ferramenta ITSM externa.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [02 - Matriz de criticidade e aprovação automática](02%20-%20Matriz%20de%20criticidade%20e%20aprovacao%20automatica.md)
- [03 - Arquitetura, persistência e contingência](03%20-%20Arquitetura%2C%20persistencia%20e%20contingencia.md)
- [07 - Botões Aprovar, Rejeitar e Cancelar](07%20-%20Botoes%20Aprovar%2C%20Rejeitar%20e%20Cancelar.md)

## Texto original

**Origem:** `features docs/aprovacoes-slack.md`

> # **Aplicativo de Governança e Aprovação de Apps no Slack Enterprise**
>
> ## **PARTE I – A IDEIA**
>
> ### **1. Conceito**
>
> Desenvolver um **aplicativo interno de governança dentro do próprio Slack**, que substitui o fluxo nativo de aprovação de instalações por um processo automatizado e personalizado.
>
> O colaborador continua solicitando aplicativos normalmente. A diferença é que o pedido não vai mais para a interface nativa: ele é encaminhado ao aplicativo da empresa, que analisa as permissões (*scopes*) solicitadas e decide o encaminhamento.
>
> ### **3. Canal de governança como registro oficial**
>
> **Todas as solicitações serão registradas no canal de governança, inclusive as aprovadas automaticamente.** O canal funciona como registro histórico e visual de todas as operações, e cada registro deve conter:
>
> - Identificador único da solicitação.
> - Aplicativo e solicitante.
> - Permissões solicitadas e classificação de cada uma.
> - Decisão (automática ou humana) e horário.
>
> ### **4. Interface personalizada**
>
> Nas solicitações que exigem avaliação humana, o aplicativo publica uma mensagem própria no canal, contendo:
>
> - Nome e descrição do aplicativo.
> - Nome do solicitante.
> - Lista completa de permissões, com a descrição funcional e a criticidade de cada uma.
> - Botões para **aprovar** ou **restringir**.
>
> Como o aplicativo é o autor da mensagem, o layout é personalizável e a mensagem pode ser atualizada conforme a decisão da equipe.
>
> ## **PARTE II – FUNCIONAMENTO NA PRÁTICA**
>
> ### **5. Fluxo de ponta a ponta**
>
> 1. O colaborador solicita um aplicativo no Slack.
> 2. O sistema recebe o pedido e analisa todas as permissões.
> 3. **Baixo risco:** aprovação automática e registro no canal.
> 4. **Média ou alta criticidade (ou scope não classificado):** mensagem no canal com os botões de decisão.
> 5. A equipe aprova ou restringe pela própria mensagem.
> 6. A mensagem é atualizada e a decisão fica registrada no canal.

**Origem:** `features docs/aprovacoes-slack.md`

> ## **PARTE IV – DÚVIDAS A PLANEJAR**
>
> |Tema|Ponto a definir|
> |---|---|
> |Equipe avaliadora|Quem participa do canal de governança e quem pode aprovar ou restringir.|
> |Integração com ITSM|Se o aplicativo abrirá chamados em uma ferramenta ITSM externa.|

**Origem:** `features docs/aprovacoes-slack.md`

> ## **RESULTADO ESPERADO**
>
> Um fluxo de aprovação de aplicativos **automatizado, centralizado e personalizável**, que reduz o trabalho manual da equipe, mantém o controle sobre as permissões concedidas e deixa no canal de governança o registro de todas as operações.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
