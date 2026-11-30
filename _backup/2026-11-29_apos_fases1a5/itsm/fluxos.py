"""Reconhecimento de mensagens para os fluxos automáticos (sem dependência do Slack).

Um fluxo casa com uma mensagem quando:
  * se tiver projetos: a mensagem cita um deles, seja por chave de card (GMUD-123)
    ou pelo nome solto (\"projeto GMUD\", \"core banking\");
  * se tiver palavras-chave: a mensagem contém ao menos uma delas.
Acentos e maiúsculas são ignorados. Entre vários fluxos, vence o mais específico.
"""
import re
import unicodedata

PADRAO_CHAVE_JIRA = re.compile(r"\b([A-Z][A-Z0-9]+)-(\d+)\b")


def normalizar(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", sem_acento.lower()).strip()


def extrair_chaves_jira(texto: str) -> list[str]:
    """Chaves de card citadas (ex: ['GMUD-123']), na ordem, sem repetição."""
    vistas = []
    for proj, num in PADRAO_CHAVE_JIRA.findall(texto or ""):
        chave = f"{proj}-{num}"
        if chave not in vistas:
            vistas.append(chave)
    return vistas


def extrair_projetos_jira(texto: str) -> set[str]:
    return {proj for proj, _ in PADRAO_CHAVE_JIRA.findall(texto or "")}


def detectar_projeto(texto: str, projetos: list[str]) -> str | None:
    """Retorna o primeiro projeto configurado citado na mensagem (por chave ou por nome)."""
    prefixos = extrair_projetos_jira(texto)
    tn = normalizar(texto)
    for p in projetos:
        if p.strip().upper() in prefixos:
            return p
        pn = normalizar(p)
        if pn and re.search(rf"(?<![a-z0-9]){re.escape(pn)}(?![a-z0-9])", tn):
            return p
    return None


def avaliar_fluxo(fluxo: dict, texto: str):
    """Retorna (pontuacao, projeto_detectado) se o fluxo casa com o texto, senão None."""
    projetos = [p for p in fluxo.get("projetos", []) if p.strip()]
    palavras = [w for w in fluxo.get("palavras", []) if w.strip()]
    if not projetos and not palavras:
        return None

    projeto = None
    if projetos:
        projeto = detectar_projeto(texto, projetos)
        if not projeto:
            return None

    tn = normalizar(texto)
    acertos = [w for w in palavras if normalizar(w) in tn]
    if palavras and not acertos:
        return None

    return (2 if projeto else 0) + len(acertos), projeto


def escolher_fluxo(fluxos: list[dict], texto: str):
    """Melhor fluxo para a mensagem: (fluxo, projeto) ou (None, None)."""
    melhor, melhor_pontos, melhor_projeto = None, -1, None
    for f in fluxos:
        resultado = avaliar_fluxo(f, texto)
        if resultado and resultado[0] > melhor_pontos:
            melhor, (melhor_pontos, melhor_projeto) = f, resultado
    return melhor, melhor_projeto


def valores_da_mensagem(variaveis: list[str], texto: str, projeto: str | None) -> dict:
    """Preenche variáveis do snippet com dados da mensagem (card Jira e projeto)."""
    valores = {}
    chaves = extrair_chaves_jira(texto)
    for var in variaveis:
        if "jira" in var.lower() and chaves:
            valores[var] = chaves[0]
        elif "projeto" in var.lower() or "project" in var.lower():
            if projeto:
                valores[var] = projeto
            elif chaves:
                valores[var] = chaves[0].split("-")[0]
    return valores
