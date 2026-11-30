"""ITSM Assistant: ponto de entrada do bot de Slack (/t, /notas, /fluxos).

O código fica no pacote `itsm/`:
    itsm/config.py     configurações (caminho do banco, URL do Jira, nomes dos comandos)
    itsm/db.py         camada SQLite e migrações
    itsm/motor.py      variáveis, validação e renderização
    itsm/fluxos.py     reconhecimento de mensagens para os fluxos automáticos
    itsm/views.py      telas (Block Kit)
    itsm/listeners.py  handlers do Slack

Diagnóstico de lentidão: com ITSM_LOG_TEMPOS=1 no .env, o terminal mostra quanto tempo
cada evento leva para chegar e quanto cada chamada à API do Slack demora.
"""
import logging
import os
import time

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from slack_sdk import WebClient

from itsm.db import init_db
from itsm.listeners import registrar_listeners

load_dotenv()
LOG_TEMPOS = os.environ.get("ITSM_LOG_TEMPOS", "0") == "1"
log = logging.getLogger("itsm.tempos")


app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

if LOG_TEMPOS:
    logging.basicConfig(level=logging.WARNING, format="%(asctime)s.%(msecs)03d %(message)s", datefmt="%H:%M:%S")
    log.setLevel(logging.INFO)

    # O Bolt cria um WebClient novo a cada evento, então o cronômetro é aplicado na própria classe.
    _api_call_original = WebClient.api_call

    def _api_call_cronometrado(self, api_method, **kwargs):
        inicio = time.perf_counter()
        try:
            return _api_call_original(self, api_method, **kwargs)
        finally:
            log.info("  API %-22s %5.0f ms", api_method, (time.perf_counter() - inicio) * 1000)

    WebClient.api_call = _api_call_cronometrado

    @app.middleware
    def registrar_evento(body, next):
        acao = (body.get("actions") or [{}])[0].get("action_id") or body.get("command") or \
            (body.get("view") or {}).get("callback_id") or (body.get("event") or {}).get("type") or ""
        log.info("RECEBIDO %s %s", body.get("type", "command"), acao)
        next()

registrar_listeners(app)


if __name__ == "__main__":
    init_db()
    print("ITSM Assistant rodando! (/t, /notas, /fluxos)" + ("  [medindo tempos]" if LOG_TEMPOS else ""))
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    handler.start()
