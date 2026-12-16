# 09 - Pedir detalhes ao solicitante

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | 08/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

A equipe clica em um botão, e o bot manda um formulário com justificativa por permissão. O bot pergunta uma vez só; depois, o administrador conversa direto.

## Como saber se está implementado

- [ ] Há um botão no pedido para pedir detalhes
- [ ] O formulário pede justificativa de cada permissão e um comentário sobre o uso
- [ ] A resposta volta para a equipe decidir
- [ ] O bot não pergunta duas vezes e sugere conversar direto com a pessoa

## Em aberto

- Como combinar com a mensagem pronta do modal (tópico 8), que também pergunta ao usuário.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [08 - Modal Revisar permissões](08%20-%20Modal%20Revisar%20permissoes.md)
- [10 - Pedido automático de descrição](10%20-%20Pedido%20automatico%20de%20descricao.md)

## Texto original

**Origem:** `aprovacoes/bot_responder.md`

> ### 08/12/2026 — Bot de aprovações: botão para o bot pedir mais detalhes ao solicitante
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> No canal de aprovações há pedidos com muitas permissões altas e médias e quase nenhuma descrição. Ideia: a equipe clica num botão no pedido, o bot pergunta ao solicitante o que falta, ele responde num formulário e a resposta volta para a equipe, que aprova ou nega.
>
> ### 08/12/2026 — Bot de aprovações: o bot pede detalhes uma vez só
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> O bot pedir informação não atrapalha. Atrapalha quando a equipe não aceita a justificativa e manda o bot perguntar de novo: a pessoa percebe que o administrador está usando o bot em vez de conversar. Regra: o bot pergunta uma vez; se a resposta não bastar, o administrador conversa direto com a pessoa. O próprio bot sugere isso em vez de mandar outra pergunta.
>
> ### 08/12/2026 — Bot de aprovações: formulário com justificativa por permissão
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> No formulário, o solicitante explica por que precisa de cada permissão e escreve um comentário a mais sobre como vai usar o app. Com isso a equipe já aprova ou nega; se for negar, conversa com a pessoa de uma vez.

**Origem:** `aprovacoes/regra_automatica .md`

> E adicionar meus outros 3 pontos:
>
> - adicionar o bot enviar mensagem

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
