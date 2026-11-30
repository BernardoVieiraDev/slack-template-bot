# Slack Template Bot (`/t`)

Bot de produtividade para Slack construído com **Python**, **Slack Bolt (Socket Mode)** e **SQLite**. Permite criar, gerenciar e preencher templates dinâmicos de mensagens (como validações de cards no Jira e comunicados operacionais) diretamente dentro de modais do Slack, com isolamento por **usuário** ou por **canal**.

---

## Principais Funcionalidades

* **Escopos Isolados (`👤 Pessoal` e `📍 Por Canal`):**
  * Templates **Pessoais** são visíveis apenas para quem os criou, em qualquer chat.
  * Templates **De Canal** aparecem automaticamente para todos os membros sempre que `/t` é executado dentro daquele canal específico.
* **Acesso Rápido em 1 Clique:** Exibe até os **4 templates mais usados** no contexto atual como botões de destaque verde no topo do modal.
* **Busca Dinâmica (`external_select`):** Filtro em tempo real por nome ou categoria do template.
* **Atalho Direto por Comando:**
  * `/t` — Abre o modal principal.
  * `/t <nome>` — Abre o preenchimento direto do template (ou gera a mensagem na hora se não houver campos manuais).
  * `/t <nome> <valor>` — Se o template tiver apenas 1 campo manual (ex: `/t Validar Card WB-15`), preenche e exibe a mensagem pronta imediatamente.
  * `/t novo` — Abre direto a tela de criação de template.
  * `/t opcoes` — Abre direto o gerenciamento de listas suspensas (`static_select`).
* **Motor de Variáveis Inteligente:**
  * **Automáticas:** `{{saudacao}}` (Bom dia / Boa tarde / Boa noite calculados pelo fuso horário do usuário no Slack) e `{{data}}` (`DD/MM/AAAA`).
  * **Jira Auto-Link:** Qualquer variável contendo `jira` (ex: `{{link_jira}}`) aceita apenas a chave do card (`WB-15`) e converte automaticamente para a URL completa do Jira.
  * **Listas de Opções (`dropdown`):** Variáveis cadastradas em *Listas de Opções* (ex: `{{projeto}}`) viram menus suspensos automaticamente no preenchimento.
  * **Texto Livre:** Qualquer outra tag `{{nome_campo}}` vira um campo de texto obrigatório.

---

## Estrutura do Projeto

```text
├── app_v2.py        # Ponto de entrada (python app_v2.py)
├── itsm/
│   ├── config.py    # Caminho do banco, URL do Jira, ícones
│   ├── db.py        # SQLite: templates, listas de opções, demandas + migrações
│   ├── motor.py     # Variáveis, validação e renderização
│   ├── views.py     # Modais (Block Kit)
│   └── listeners.py # Handlers do Slack
├── _backup/         # Cópias de segurança antes de mudanças grandes
├── templates.db     # Banco SQLite gerado automaticamente na primeira execução
├── .env             # Variáveis de ambiente (Tokens do Slack)
├── README.md        # Documentação de uso e setup
└── AGENTS.md        # Guia de arquitetura e regras para assistentes de IA
```

---

## Instalação e Configuração

### 1. Dependências Python

Crie um ambiente virtual e instale as bibliotecas necessárias:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install slack_bolt python-dotenv
```

### 2. Configuração no Slack App (`api.slack.com/apps`)

1. **Socket Mode:** Ative o *Socket Mode* e gere um **App-Level Token** (`xapp-...`) com escopo `connections:write`.
2. **OAuth & Permissions (Bot Token Scopes):** Adicione:
   * `commands` (para registrar o `/t`)
   * `users:read` (para detectar o fuso horário da `{{saudacao}}`)
3. **Slash Commands:** Crie o comando `/t`.
4. **Interactivity & Shortcuts:** Ative a interatividade (*Interactivity: On*) — necessário para modais, botões e o campo de busca dinâmica (`Options Load URL` gerenciado via Socket Mode).

### 3. Variáveis de Ambiente (`.env`)

Crie um arquivo `.env` na raiz do projeto:

```env
SLACK_BOT_TOKEN=xoxb-seu-bot-token-aqui
SLACK_APP_TOKEN=xapp-seu-app-token-aqui
```

### 4. Execução

```bash
python app_v2.py
```