# ITSM Assistant (`/t`)

Bot de Slack em **Python**, **Slack Bolt (Socket Mode)** e **SQLite** para o atendimento ITSM: snippets de mensagem prontos para copiar, lembretes de processo organizados por tipo de demanda e fluxos automáticos que reconhecem o projeto Jira citado numa mensagem e respondem sozinhos.

---

## Como usar

São três comandos, um para cada função:

| Comando | O que faz |
|---|---|
| `/t` | **Snippets**: mais usados, busca, navegação por demanda (em canais) e botão Gerenciar |
| `/t <nome>` | Abre direto um snippet |
| `/t <nome> <valor>` | Snippet com 1 campo manual sai pronto (ex: `/t Validar Card WB-15`) |
| `/t novo` · `/t opcoes` | Novo snippet · Listas de opções |
| `/notas` | **Notas** de processo do canal, por tipo de demanda |
| `/notas <nome>` · `/notas nova` | Abre uma nota direto · Nova nota |
| `/fluxos` | **Fluxos automáticos** do canal |
| Menu ⋮ de uma mensagem → **Responder com snippet** | Abre os snippets **a partir de qualquer mensagem, inclusive em threads** (comandos `/` de apps não funcionam em threads no Slack). Se a mensagem cita um card (`GMUD-123`), o `{{link_jira}}` já vem preenchido |

Os nomes `/notas` e `/fluxos` podem ser trocados no `.env` (`ITSM_CMD_NOTAS`, `ITSM_CMD_FLUXOS`; e `ITSM_CMD_SNIPPETS` para o `/t`).

### Snippets, notas e demandas
* **Snippets pessoais:** só você vê, em qualquer chat. **Não** são separados por demanda (use a categoria, opcional, para achar na busca).
* **Snippets do canal:** todos do canal veem. Podem ser organizados por **demanda** (opcional).
* **Notas:** nota de processo, só leitura (ex: “quem aprova e em que ordem”). Só existem em canal e sempre dentro de uma demanda. Cada nota abre numa tela própria.
* **Demandas:** cada canal tem as próprias, com até 2 níveis (ex: `Aprovações › GCT`). São as mesmas para snippets e notas, mas cada comando só mostra as demandas que têm itens dele. Criadas em *Demandas do canal* (no `/notas` ou em Gerenciar do `/t`).

### Navegação
As telas se empilham: o botão **Voltar** do modal retorna à tela anterior (limite do Slack: 3 telas; ao chegar no limite, a tela atual é substituída). No `/t`, criar snippet, listas e demandas ficam no botão **Gerenciar**, fora do caminho de quem só quer usar. Para editar um item, use o botão **Editar** dele; **Excluir** fica dentro da edição.

### Fluxos automáticos (`/fluxos`)
O bot lê as **mensagens novas** do canal (não as de thread). Um fluxo casa quando a mensagem cita um dos **projetos** (pela chave do card, ex: `GMUD-123`, ou pelo nome) e/ou contém uma das **palavras-chave** (acentos e maiúsculas são ignorados). Vence o fluxo mais específico. A resposta é um snippet de canal: `{{link_jira}}` e `{{projeto}}` são preenchidos com o card/projeto citado.
* **Sugerir** (padrão): manda a resposta no privado para quem criou o fluxo revisar.
* **Responder:** responde direto na thread. Se algum campo do snippet não puder ser preenchido, ele só sugere.

### Variáveis
* **Automáticas:** `{{saudacao}}` (Bom dia/Boa tarde/Boa noite no fuso do usuário) e `{{data}}`.
* **Jira:** variáveis com `jira` no nome aceitam a chave (`WB-15`) e viram link.
* **Listas de opções:** variáveis cadastradas em Listas viram menu suspenso.
* **Texto livre:** qualquer outra `{{nome}}`.

---

## Estrutura do Projeto

```text
├── app_v2.py        # Ponto de entrada (python app_v2.py)
├── itsm/
│   ├── config.py    # Caminho do banco, URL do Jira, ícones
│   ├── db.py        # SQLite: templates, demandas, listas, fluxos + migrações
│   ├── motor.py     # Variáveis, validação e renderização
│   ├── fluxos.py    # Reconhecimento de projeto/palavras nas mensagens
│   ├── views.py     # Telas (Block Kit)
│   └── listeners.py # Handlers do Slack (/t, ações, modais, evento de mensagem)
├── templates.db     # Banco SQLite (migrado automaticamente ao iniciar)
├── _backup/         # Cópias de segurança antes de mudanças grandes
├── readme.md
└── agents.md        # Guia de arquitetura para assistentes de IA
```

---

## Instalação e Configuração

### 1. Dependências Python

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/Mac: source .venv/bin/activate)
pip install slack_bolt python-dotenv
```

### 2. Configuração no Slack App (`api.slack.com/apps`)

1. **Socket Mode:** ativo, com **App-Level Token** (`xapp-...`) de escopo `connections:write`.
2. **OAuth & Permissions → Bot Token Scopes:**
   * `commands` (comando `/t`)
   * `users:read` (fuso horário da `{{saudacao}}`)
   * `chat:write` (fluxos: responder na thread e mandar sugestões no privado)
   * `channels:history` e `groups:history` (fluxos: ler mensagens de canais públicos e privados)
3. **Event Subscriptions:** ative e assine os eventos de bot `message.channels` e `message.groups`.
4. **Slash Commands:** crie os três: `/t`, `/notas` e `/fluxos` (ou os nomes que você definir no `.env`).
5. **Interactivity & Shortcuts:** ativo (modais, botões e busca dinâmica). Em **Shortcuts → Create New Shortcut → On messages**: nome `Responder com snippet`, descrição curta, **Callback ID** `responder_com_snippet`.
6. **Reinstale o app** no workspace após adicionar escopos, e **adicione o bot aos canais** onde os fluxos devem rodar (`/invite @nome-do-bot`).

### 3. Variáveis de Ambiente (`.env`)

```env
SLACK_BOT_TOKEN=xoxb-seu-bot-token-aqui
SLACK_APP_TOKEN=xapp-seu-app-token-aqui

# Opcional: nomes dos comandos (padrão: /t, /notas, /fluxos)
# ITSM_CMD_NOTAS=/notas
# ITSM_CMD_FLUXOS=/fluxos

# Opcional: mostra no terminal o tempo de cada evento e chamada ao Slack (diagnóstico de lentidão)
# ITSM_LOG_TEMPOS=1
```

### 4. Execução

```bash
python app_v2.py
```
