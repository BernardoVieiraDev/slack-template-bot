# 12 - Lembretes em horários fixos

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 07/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Em horários configuráveis, o bot informa quantas solicitações faltam, marca o time e abre a lista de pendências.

## Como saber se está implementado

- [ ] Os horários são configuráveis
- [ ] A mensagem mostra a quantidade e marca o time
- [ ] Um botão abre a lista com link para cada solicitação
- [ ] Há link para a página de aprovações
- [ ] Sem pendências, nada é enviado

## Em aberto

- Definir os horários e o link da página de aprovações.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [01 - Conceito e fluxo do app](01%20-%20Conceito%20e%20fluxo%20do%20app.md)

## Texto original

**Origem:** `features docs/melhoria aprovacoes.md`

> 4. Lembretes em horários fixos
> - Em horários pré-definidos (configuráveis, ex.: <HORÁRIOS>), e não a cada hora, o bot posta no canal uma mensagem simples, como "Faltam X solicitações para atender", marcando o time/grupo responsável.
> - Essa mensagem tem um botão que abre um modal listando as solicitações pendentes e onde cada uma está (link para a mensagem/thread de cada uma).
> - Incluir também um botão/link para a página de aprovações (<LINK DE APROVAÇÕES>), que abre direto no navegador.
> - Se não houver pendências, não enviar nada (ou confirme comigo).

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
