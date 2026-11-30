"""Motor de variáveis, validação e renderização."""
import re
import threading
import time
from datetime import datetime, timedelta, timezone

from .config import JIRA_BASE_URL


# ==============================================================================
# 2. MOTOR DE VARIÁVEIS, VALIDAÇÃO E RENDERIZAÇÃO
# ==============================================================================
VARIAVEIS_AUTOMATICAS = {"saudacao", "data"}


def extrair_variaveis(corpo: str) -> list[str]:
    encontradas = re.findall(r"\{\{([a-zA-Z0-9_]+)\}\}", corpo)
    return list(dict.fromkeys(encontradas))


# Cache do fuso horário por usuário: evita chamar users.info (≈0,3–1 s de rede) a cada mensagem gerada.
_CACHE_FUSO: dict[str, tuple[int, float]] = {}
_TTL_FUSO = 6 * 3600
_FUSO_PADRAO = -10800  # America/Sao_Paulo


def _offset_usuario(client, user_id: str) -> int:
    agora = time.time()
    cache = _CACHE_FUSO.get(user_id)
    if cache and cache[1] > agora:
        return cache[0]
    try:
        offset = client.users_info(user=user_id)["user"].get("tz_offset", _FUSO_PADRAO)
        _CACHE_FUSO[user_id] = (offset, agora + _TTL_FUSO)
        return offset
    except Exception:
        return cache[0] if cache else _FUSO_PADRAO


def aquecer_fuso(client, user_id: str):
    """Busca o fuso em segundo plano (chamado ao abrir um comando), para a seleção não esperar a rede."""
    cache = _CACHE_FUSO.get(user_id)
    if not cache or cache[1] <= time.time():
        threading.Thread(target=_offset_usuario, args=(client, user_id), daemon=True).start()


def obter_valores_automaticos(client, user_id: str) -> dict:
    offset_segundos = _offset_usuario(client, user_id)

    agora_usuario = datetime.now(timezone(timedelta(seconds=offset_segundos)))
    hora = agora_usuario.hour

    if 5 <= hora < 12:
        saudacao = "Bom dia"
    elif 12 <= hora < 18:
        saudacao = "Boa tarde"
    else:
        saudacao = "Boa noite"

    return {
        "saudacao": saudacao,
        "data": agora_usuario.strftime("%d/%m/%Y"),
    }


def normalizar_e_validar_campo(nome: str, valor: str) -> tuple[bool, str]:
    valor = (valor or "").strip()
    if not valor:
        return False, f"O campo '{nome}' é obrigatório."

    if "jira" in nome.lower():
        padrao_chave = r"^[A-Z][A-Z0-9]+-\d+$"
        padrao_url = r"^https?://.+/browse/[A-Z][A-Z0-9]+-\d+$"
        if re.match(padrao_chave, valor.upper()):
            return True, f"{JIRA_BASE_URL}{valor.upper()}"
        if re.match(padrao_url, valor, re.IGNORECASE):
            return True, valor
        return False, "Informe um card válido (ex: WB-15) ou URL de browse do Jira."

    if "link" in nome.lower() or "url" in nome.lower():
        if not re.match(r"^https?://\S+$", valor):
            return False, "Informe um link válido começando com http:// ou https://"

    return True, valor


def renderizar_mensagem(corpo: str, valores: dict) -> tuple[bool, str]:
    texto = corpo
    for chave, val in valores.items():
        texto = texto.replace(f"{{{{{chave}}}}}", val)

    sobrando = re.findall(r"\{\{([a-zA-Z0-9_]+)\}\}", texto)
    if sobrando:
        return False, f"Parâmetros não preenchidos: {', '.join(sobrando)}"

    return True, texto


def is_canal_compartilhado(channel_id: str, channel_name: str) -> bool:
    """Identifica se o comando foi chamado de um canal (público/privado) e não de uma DM."""
    if not channel_id:
        return False
    if channel_name == "directmessage":
        return False
    return channel_id.startswith(("C", "G"))
