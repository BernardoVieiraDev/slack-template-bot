# **Aplicativo de Governança e Aprovação de Apps no Slack Enterprise**

## **PARTE I – A IDEIA**

### **1. Conceito**

Desenvolver um **aplicativo interno de governança dentro do próprio Slack**, que substitui o fluxo nativo de aprovação de instalações por um processo automatizado e personalizado.

O colaborador continua solicitando aplicativos normalmente. A diferença é que o pedido não vai mais para a interface nativa: ele é encaminhado ao aplicativo da empresa, que analisa as permissões (*scopes*) solicitadas e decide o encaminhamento.

### **2. Classificação por criticidade**

O sistema terá uma matriz de criticidade com três categorias:

|Criticidade|Comportamento|
|---|---|
|Baixa|Aprovação automática, sem intervenção humana.|
|Média|Encaminhamento para avaliação da equipe.|
|Alta|Avaliação obrigatória antes de qualquer aprovação.|

**Regras de decisão:**

- Todas as permissões de baixa criticidade → aprovação automática.
- Ao menos uma permissão de média ou alta criticidade → avaliação humana.
- Permissão desconhecida ou ainda não classificada → também exige revisão.

### **3. Canal de governança como registro oficial**

**Todas as solicitações serão registradas no canal de governança, inclusive as aprovadas automaticamente.** O canal funciona como registro histórico e visual de todas as operações, e cada registro deve conter:

- Identificador único da solicitação.
- Aplicativo e solicitante.
- Permissões solicitadas e classificação de cada uma.
- Decisão (automática ou humana) e horário.

### **4. Interface personalizada**

Nas solicitações que exigem avaliação humana, o aplicativo publica uma mensagem própria no canal, contendo:

- Nome e descrição do aplicativo.
- Nome do solicitante.
- Lista completa de permissões, com a descrição funcional e a criticidade de cada uma.
- Botões para **aprovar** ou **restringir**.

Como o aplicativo é o autor da mensagem, o layout é personalizável e a mensagem pode ser atualizada conforme a decisão da equipe.

## **PARTE II – FUNCIONAMENTO NA PRÁTICA**

### **5. Fluxo de ponta a ponta**

1. O colaborador solicita um aplicativo no Slack.
2. O sistema recebe o pedido e analisa todas as permissões.
3. **Baixo risco:** aprovação automática e registro no canal.
4. **Média ou alta criticidade (ou scope não classificado):** mensagem no canal com os botões de decisão.
5. A equipe aprova ou restringe pela própria mensagem.
6. A mensagem é atualizada e a decisão fica registrada no canal.

### **6. Ativação e transição**

A ativação precisa ser planejada, mas não feita às pressas. Ordem prevista:

1. **Desenvolver e testar em sandbox:** recebimento de solicitações, classificação, publicação no canal, botões e aprovação via API.
2. **Preparar a produção:** backend funcionando, persistência de processamento, monitoramento e acesso ao canal.
3. **Planejar a ativação com o administrador:** autorizar o aplicativo no nível Enterprise e ativar o gerenciamento personalizado.
4. **Recuperar pendências:** consultar `admin.apps.requests.list` e registrar no canal todas as solicitações aguardando decisão.
5. **Conferir a transição:** verificar se as pendentes foram registradas e se os novos pedidos estão chegando.

**Particularidade:** `admin.apps.requests.list` retorna apenas solicitações pendentes. O histórico de pedidos já aprovados ou restringidos não é transferido para o novo canal.

## **PARTE III – PARTE TÉCNICA**

### **7. Arquitetura**

|Componente|Responsabilidade|
|---|---|
|Slack App Management API|Receber e gerenciar solicitações de aplicativos.|
|Events API / Socket Mode|Receber o evento `app_requested`.|
|Backend Python (FastAPI)|Processar e coordenar as solicitações.|
|Motor de classificação|Avaliar os scopes conforme a matriz de criticidade.|
|Slack Bot|Publicar mensagens personalizadas e receber as decisões.|
|Slack Admin API|Executar aprovações e restrições.|

**Operações principais:**

- `app_requested`: recebimento de uma nova solicitação.
- `admin.apps.approve`: aprovação do aplicativo.
- `admin.apps.restrict`: restrição do aplicativo.
- `admin.apps.requests.list`: consulta de pendências (usada na transição).

### **8. Requisitos para substituir o fluxo nativo**

Não basta criar o aplicativo. A substituição só é ativada quando todas as condições abaixo são cumpridas:

|Requisito|Finalidade|
|---|---|
|`admin.apps:read`|Consultar solicitações e assinar o evento `app_requested`.|
|`admin.apps:write`|Aprovar e restringir aplicativos.|
|Assinatura de `app_requested`|Fazer o aplicativo receber as solicitações.|
|Instalação organizacional|Feita no nível Enterprise por um Org Admin ou Org Owner.|

Cumpridos os requisitos, o Slack ativa automaticamente o gerenciamento nos workspaces da organização e encaminha as solicitações ao aplicativo.

### **9. Persistência**

O desenvolvimento será feito **sem banco de dados próprio**. As funções ficam divididas assim:

- **Canal do Slack:** registro histórico e visual das solicitações e decisões.
- **Fila de processamento:** garante que solicitações recebidas não se percam se o backend reiniciar ou ficar indisponível (formato em análise, ver Parte IV).

### **10. Disponibilidade e contingência**

Como o aplicativo substitui o fluxo nativo, sua disponibilidade é fundamental. Pontos previstos:

- Redundância do backend (duas ou mais instâncias).
- Monitoramento contínuo.
- Proteção contra processamento duplicado de eventos.
- Procedimento de recuperação para restaurar o fluxo nativo em caso de falha grave.

**Importante:** os dois mecanismos de aprovação não funcionam simultaneamente como alternativas independentes. A recuperação exige reverter a configuração de gerenciamento do aplicativo.

## **PARTE IV – DÚVIDAS A PLANEJAR**

|Tema|Ponto a definir|
|---|---|
|Persistência|Formato e tecnologia da fila de processamento, já que não haverá banco relacional.|
|Matriz de criticidade|Classificação de cada scope nas três faixas e a descrição funcional em português.|
|Scopes desconhecidos|Como serão tratados e como a matriz será atualizada ao surgirem novos scopes.|
|Criticidade alta|Se o fluxo será apenas avaliação obrigatória ou se haverá bloqueio automático (`restrict`) em algum caso.|
|Permissões opcionais|Se haverá aprovação parcial de scopes (`bot_scopes` e `user_scopes`) quando a aplicação pedir permissões opcionais excessivas.|
|Equipe avaliadora|Quem participa do canal de governança e quem pode aprovar ou restringir.|
|Notificação|Se e como o solicitante será avisado da decisão.|
|Integração com ITSM|Se o aplicativo abrirá chamados em uma ferramenta ITSM externa.|
|Redundância|Quantidade de instâncias, ambiente de hospedagem e mecanismo de monitoramento.|
|Contingência|Procedimento detalhado e responsáveis pela reversão ao fluxo nativo.|
|Ativação|Data, janela e responsáveis (Org Admin/Org Owner) pela instalação organizacional.|
|Histórico anterior|O que fazer com o histórico de solicitações anteriores à ativação, que não será transferido.|
|Licenciamento|Confirmação do plano Enterprise Grid/Enterprise+ na organização.|
|Auditoria|Se a Audit Logs API será usada de forma complementar ao canal.|

## **RESULTADO ESPERADO**

Um fluxo de aprovação de aplicativos **automatizado, centralizado e personalizável**, que reduz o trabalho manual da equipe, mantém o controle sobre as permissões concedidas e deixa no canal de governança o registro de todas as operações.