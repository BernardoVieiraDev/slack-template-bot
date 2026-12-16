# 10 - Pedido automático de descrição

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | 08/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Pedido sem descrição e com permissão de risco recebe o formulário sozinho, e o canal é avisado de que se aguarda o retorno.

## Como saber se está implementado

- [ ] O formulário é enviado sozinho quando há risco e falta descrição
- [ ] O canal avisa que a mensagem foi automática e que aguarda o usuário

## Em aberto

- Disparar a partir do risco médio ou só do alto.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [02 - Matriz de criticidade e aprovação automática](02%20-%20Matriz%20de%20criticidade%20e%20aprovacao%20automatica.md)
- [06 - Descrição do usuário na mensagem](06%20-%20Descricao%20do%20usuario%20na%20mensagem.md)
- [09 - Pedir detalhes ao solicitante](09%20-%20Pedir%20detalhes%20ao%20solicitante.md)

## Texto original

**Origem:** `aprovacoes/bot_responder.md`

> ### 08/12/2026 — Bot de aprovações: pedido automático quando há permissão de risco sem descrição
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Se o pedido vier sem descrição e com permissões de risco, o bot manda o formulário sozinho, sem a equipe clicar. Quando o bot cobra, a equipe fica mais tranquila e economiza tempo.
>
> - Em aberto: disparar a partir do risco médio ou só a partir do alto.
> - No canal, o bot avisa que mandou a mensagem automaticamente e que está aguardando o retorno do usuário.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
