"""ITSM Assistant: ponto de entrada do bot de Slack (/t).

O código fica no pacote `itsm/`:
    itsm/config.py     configurações (caminho do banco, URL do Jira, ícones)
    itsm/db.py         camada SQLite e migrações
    itsm/motor.py      variáveis, validação e renderização
    itsm/views.py      builders de modais (Block Kit)
    itsm/listeners.py  handlers do Slack
"""
import os

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from itsm.db import init_db
from itsm.listeners import registrar_listeners

load_dotenv()

app = App(token=os.environ.get("SLACK_BOT_TOKEN"))
registrar_listeners(app)


if __name__ == "__main__":
    init_db()
    print("Slack Template Bot (Pessoal + Canal) rodando!")
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    handler.start()
