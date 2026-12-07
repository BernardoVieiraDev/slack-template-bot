Contexto: tenho um bot (Slack) que recebe solicitações de usuários pedindo aprovação de bots/apps com permissões. Quero evoluir esse bot com as funcionalidades abaixo. Antes de implementar, proponha a estrutura (fluxos, modais, mensagens e dados necessários) e aponte dúvidas ou riscos.

1. Descrição da solicitação
- A mensagem que o bot posta para os aprovadores deve incluir a descrição que o usuário escreveu ao fazer a solicitação, junto com a lista de permissões pedidas.

2. Três botões de ação
- Aprovar: aprova a solicitação.
- Rejeitar: recusa e bloqueia. O usuário não pode reenviar a mesma solicitação.
- Cancelar: recusa sem bloquear. O usuário pode reenviar depois de ajustar o pedido (ex.: tirar permissões ou explicar melhor). Avise o usuário disso na notificação de cancelamento.

3. Modal "Revisar permissões"
- Um botão na mensagem abre um modal com:
  a) a descrição do usuário;
  b) cada permissão pedida, com o nome e uma explicação clara e específica do que ela permite fazer;
  c) um controle por permissão (sugira o melhor: checkbox, toggle ou outro) para o aprovador marcar "esta permissão está ok/justificada".
- Abaixo, uma mensagem padrão para enviar ao usuário (no estilo de um bot de templates/snippets), por exemplo:
  "Boa tarde, tudo bem? Vi aqui seu bot e gostaria de saber para que você precisa das seguintes permissões:
  • <nome da permissão>: <o que ela faz>
  • ..."
- Cada permissão marcada como ok sai da mensagem na hora. A mensagem final lista só as permissões que ainda precisam de justificativa.
- Deve ser possível copiar ou enviar essa mensagem direto ao usuário pelo modal, com opção de editar antes.
- Objetivo: o que não dá para automatizar, a gente facilita; e as perguntas aos usuários ficam padronizadas.

4. Lembretes em horários fixos
- Em horários pré-definidos (configuráveis, ex.: <HORÁRIOS>), e não a cada hora, o bot posta no canal uma mensagem simples, como "Faltam X solicitações para atender", marcando o time/grupo responsável.
- Essa mensagem tem um botão que abre um modal listando as solicitações pendentes e onde cada uma está (link para a mensagem/thread de cada uma).
- Incluir também um botão/link para a página de aprovações (<LINK DE APROVAÇÕES>), que abre direto no navegador.
- Se não houver pendências, não enviar nada (ou confirme comigo).

Pontos para você avaliar e me dizer:
- Melhor componente para marcar as permissões no modal e como atualizar a mensagem em tempo real (ex.: dispatch_action + views.update).
- Riscos da mensagem padronizada (ficar genérica ou robótica) e como evitar, por exemplo com um campo livre para complementar.
- De onde vêm as explicações de cada permissão (lista mantida por nós ou documentação oficial) e como manter essa lista atualizada.
- Como guardar o estado de "bloqueado" vs "cancelado" para controlar o reenvio.