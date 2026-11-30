"""Configurações globais do ITSM Assistant."""
import os

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# O banco fica sempre na raiz do projeto, independente de onde o script é executado.
DB_PATH = os.environ.get("ITSM_DB_PATH", os.path.join(_RAIZ, "templates.db"))
JIRA_BASE_URL = "https://bernardovdev-sandbox.atlassian.net/browse/"

# Comandos do Slack (precisam existir em api.slack.com/apps > Slash Commands com o mesmo nome)
COMANDO_SNIPPETS = os.environ.get("ITSM_CMD_SNIPPETS", "/t")
COMANDO_NOTAS = os.environ.get("ITSM_CMD_NOTAS", "/notas")
COMANDO_FLUXOS = os.environ.get("ITSM_CMD_FLUXOS", "/fluxos")

# Atalho de mensagem (menu ⋮ de uma mensagem, funciona em threads). Callback ID cadastrado no Slack.
ATALHO_RESPONDER = os.environ.get("ITSM_ATALHO_RESPONDER", "responder_com_snippet")
