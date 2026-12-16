# 08 - Modal Revisar permissões

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | Sem data (arquivo salvo em 07/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Modal com descrição, explicação de cada permissão, marcação do que está justificado e mensagem pronta só com o que falta. Inclui cores por nível de risco.

## Como saber se está implementado

- [ ] Um botão na mensagem abre o modal
- [ ] O modal explica cada permissão
- [ ] Cada permissão pode ser marcada como ok
- [ ] A mensagem se atualiza na hora e lista só as pendentes
- [ ] Dá para editar, copiar ou enviar a mensagem pelo modal
- [ ] O modal mostra cores por nível de risco

## Em aberto

- Ver se as barras laterais coloridas são possíveis no modal.
- Melhor componente para marcar as permissões.
- De onde vêm as explicações e como mantê-las atualizadas.
- Como evitar que a mensagem pareça robótica.

## Evidência

Pista: a nota de 10/12/2026 diz que as barras coloridas por nível já existem na mensagem do canal; falta o modal.

## Tópicos relacionados

- [02 - Matriz de criticidade e aprovação automática](02%20-%20Matriz%20de%20criticidade%20e%20aprovacao%20automatica.md)
- [06 - Descrição do usuário na mensagem](06%20-%20Descricao%20do%20usuario%20na%20mensagem.md)
- [09 - Pedir detalhes ao solicitante](09%20-%20Pedir%20detalhes%20ao%20solicitante.md)
- [13 - Visual das mensagens no canal](13%20-%20Visual%20das%20mensagens%20no%20canal.md)

## Texto original

**Origem:** `features docs/melhoria aprovacoes.md`

> 3. Modal "Revisar permissões"
> - Um botão na mensagem abre um modal com:
>   a) a descrição do usuário;
>   b) cada permissão pedida, com o nome e uma explicação clara e específica do que ela permite fazer;
>   c) um controle por permissão (sugira o melhor: checkbox, toggle ou outro) para o aprovador marcar "esta permissão está ok/justificada".
> - Abaixo, uma mensagem padrão para enviar ao usuário (no estilo de um bot de templates/snippets), por exemplo:
>   "Boa tarde, tudo bem? Vi aqui seu bot e gostaria de saber para que você precisa das seguintes permissões:
>   • <nome da permissão>: <o que ela faz>
>   • ..."
> - Cada permissão marcada como ok sai da mensagem na hora. A mensagem final lista só as permissões que ainda precisam de justificativa.
> - Deve ser possível copiar ou enviar essa mensagem direto ao usuário pelo modal, com opção de editar antes.
> - Objetivo: o que não dá para automatizar, a gente facilita; e as perguntas aos usuários ficam padronizadas.

**Origem:** `features docs/melhoria aprovacoes.md`

> Pontos para você avaliar e me dizer:
> - Melhor componente para marcar as permissões no modal e como atualizar a mensagem em tempo real (ex.: dispatch_action + views.update).
> - Riscos da mensagem padronizada (ficar genérica ou robótica) e como evitar, por exemplo com um campo livre para complementar.
> - De onde vêm as explicações de cada permissão (lista mantida por nós ou documentação oficial) e como manter essa lista atualizada.

**Origem:** `aprovacoes/bot_responder.md`

> • 10/12/2026 – Bot de aprovações: no modal, usar as barras laterais coloridas por nível, como já acontece na mensagem (verde para tranquila, amarela, vermelha). Em aberto: ver se é possível.

**Origem:** `aprovacoes/regra_automatica .md`

> E adicionar meus outros 3 pontos:
> - melhorar o modal e talvez a mensagem

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
