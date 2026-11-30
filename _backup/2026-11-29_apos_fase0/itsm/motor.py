"""Motor de variáveis, validação e renderização."""
import re
from datetime import datetime, timedelta, timezone

from .config import JIRA_BASE_URL


# ==============================================================================
# 2. MOTOR DE VARIÁVEIS, VALIDAÇÃO E RENDERIZAÇÃO
# ==============================================================================
VARIAVEIS_AUTOMATICAS = {"saudacao", "data"}


def extrair_variaveis(corpo: str) -> list[str]:
    encontradas = re.findall(r"\{\{([a-zA-Z0-9_]+)\}\}", corpo)
    return list(dict.fromkeys(encontradas))


def obter_valores_automaticos(client, user_id: str) -> dict:
    offset_segundos = -10800
    try:
        info = client.users_info(user=user_id)
        offset_segundos = info["user"].get("tz_offset", -10800)
    except Exception:
        pass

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
