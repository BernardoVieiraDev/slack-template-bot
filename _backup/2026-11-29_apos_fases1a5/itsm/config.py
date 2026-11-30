"""Configurações globais do ITSM Assistant."""
import os

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# O banco fica sempre na raiz do projeto, independente de onde o script é executado.
DB_PATH = os.environ.get("ITSM_DB_PATH", os.path.join(_RAIZ, "templates.db"))
JIRA_BASE_URL = "https://bernardovdev-sandbox.atlassian.net/browse/"

ICONES_ESCOPO = {
    "pessoal": "👤",
    "canal": "📍",
}
