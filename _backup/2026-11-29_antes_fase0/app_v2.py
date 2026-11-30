import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

load_dotenv()

app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

DB_PATH = "templates.db"
JIRA_BASE_URL = "https://bernardovdev-sandbox.atlassian.net/browse/"

ICONES_ESCOPO = {
    "pessoal": "👤",
    "canal": "📍",
}


# ==============================================================================
# 1. CAMADA DE BANCO DE DADOS (SQLite - Pessoal e Por Canal + Migração)
# ==============================================================================
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            escopo TEXT NOT NULL DEFAULT 'pessoal',
            user_id TEXT NOT NULL DEFAULT '',
            channel_id TEXT NOT NULL DEFAULT '',
            slug TEXT NOT NULL,
            categoria TEXT NOT NULL,
            corpo TEXT NOT NULL,
            usos INTEGER DEFAULT 0
        )
    """)

    # Migração automática: preserva dados existentes e adiciona colunas novas
    c.execute("PRAGMA table_info(templates)")
    colunas_existentes = {row[1] for row in c.fetchall()}
    if "escopo" not in colunas_existentes:
        c.execute("ALTER TABLE templates ADD COLUMN escopo TEXT NOT NULL DEFAULT 'pessoal'")
    if "channel_id" not in colunas_existentes:
        c.execute("ALTER TABLE templates ADD COLUMN channel_id TEXT NOT NULL DEFAULT ''")

    c.execute("""
        CREATE TABLE IF NOT EXISTS listas_opcoes (
            nome TEXT PRIMARY KEY,
            opcoes_json TEXT NOT NULL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios_inicializados (
            user_id TEXT PRIMARY KEY
        )
    """)

    c.execute("SELECT COUNT(*) FROM listas_opcoes")
    if c.fetchone()[0] == 0:
        iniciais = [
            ("projeto", json.dumps(["Portal ITSM", "App Mobile", "Core Banking", "Infraestrutura"])),
            ("urgente", json.dumps(["Não", "Sim"])),
        ]
        c.executemany("INSERT INTO listas_opcoes (nome, opcoes_json) VALUES (?, ?)", iniciais)

    conn.commit()
    conn.close()


def salvar_lista_opcoes(nome: str, opcoes: list[str]):
    nome_limpo = re.sub(r"[^a-z0-9_]", "", nome.lower().strip())
    opcoes_limpas = [o.strip() for o in opcoes if o.strip()]
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO listas_opcoes (nome, opcoes_json)
        VALUES (?, ?)
        ON CONFLICT(nome) DO UPDATE SET opcoes_json=excluded.opcoes_json
        """,
        (nome_limpo, json.dumps(opcoes_limpas, ensure_ascii=False)),
    )
    conn.commit()
    conn.close()


def obter_todas_listas_opcoes() -> dict[str, list[str]]:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT nome, opcoes_json FROM listas_opcoes ORDER BY nome ASC")
    rows = c.fetchall()
    conn.close()
    return {r[0]: json.loads(r[1]) for r in rows}


def garantir_templates_iniciais(user_id: str):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT 1 FROM usuarios_inicializados WHERE user_id = ?", (user_id,))
    if not c.fetchone():
        c.execute("INSERT INTO usuarios_inicializados (user_id) VALUES (?)", (user_id,))
        c.execute(
            """
            INSERT INTO templates (escopo, user_id, channel_id, slug, categoria, corpo, usos)
            VALUES ('pessoal', ?, '', 'Validar Card', 'Validação', ?, 1)
            """,
            (
                user_id,
                "{{saudacao}}! Td bem?\n\nEstou responsável pelo seu card {{link_jira}}.\n\nPode validar por gentileza?",
            ),
        )
        conn.commit()
    conn.close()


def _verificar_duplicidade_escopo(c, escopo: str, user_id: str, channel_id: str, nome: str, ignorar_id: int = None):
    query = "SELECT id FROM templates WHERE escopo = ? AND LOWER(slug) = LOWER(?)"
    params = [escopo, nome]

    if escopo == "pessoal":
        query += " AND user_id = ?"
        params.append(user_id)
    elif escopo == "canal":
        query += " AND channel_id = ?"
        params.append(channel_id)

    if ignorar_id:
        query += " AND id != ?"
        params.append(ignorar_id)

    c.execute(query, params)
    return c.fetchone()


def salvar_template(
    user_id: str,
    channel_id: str,
    escopo: str,
    slug: str,
    categoria: str,
    corpo: str,
    template_id_edicao: int = None,
) -> tuple[bool, str]:
    nome_limpo = re.sub(r"\s+", " ", slug.strip())
    owner_user = user_id if escopo == "pessoal" else ""
    owner_channel = channel_id if escopo == "canal" else ""

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    if template_id_edicao:
        duplicado = _verificar_duplicidade_escopo(
            c, escopo, owner_user, owner_channel, nome_limpo, ignorar_id=template_id_edicao
        )
        if duplicado:
            conn.close()
            return False, f"Já existe um template '{nome_limpo}' neste mesmo escopo."

        c.execute(
            """
            UPDATE templates
            SET escopo = ?, user_id = ?, channel_id = ?, slug = ?, categoria = ?, corpo = ?
            WHERE id = ?
            """,
            (escopo, owner_user, owner_channel, nome_limpo, categoria.strip(), corpo.strip(), template_id_edicao),
        )
        conn.commit()
        conn.close()
        return True, nome_limpo

    existente = _verificar_duplicidade_escopo(c, escopo, owner_user, owner_channel, nome_limpo)
    if existente:
        c.execute(
            "UPDATE templates SET slug = ?, categoria = ?, corpo = ? WHERE id = ?",
            (nome_limpo, categoria.strip(), corpo.strip(), existente[0]),
        )
    else:
        c.execute(
            """
            INSERT INTO templates (escopo, user_id, channel_id, slug, categoria, corpo, usos)
            VALUES (?, ?, ?, ?, ?, ?, 0)
            """,
            (escopo, owner_user, owner_channel, nome_limpo, categoria.strip(), corpo.strip()),
        )

    conn.commit()
    conn.close()
    return True, nome_limpo


def excluir_template_por_id(template_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    conn.commit()
    conn.close()


def buscar_template_por_id(template_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT id, escopo, user_id, channel_id, slug, categoria, corpo FROM templates WHERE id = ?",
        (template_id,),
    )
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row[0],
        "escopo": row[1],
        "user_id": row[2],
        "channel_id": row[3],
        "slug": row[4],
        "categoria": row[5],
        "corpo": row[6],
    }


def _listar_visiveis_sql(user_id: str, channel_id: str) -> list[tuple]:
    garantir_templates_iniciais(user_id)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Prioridade: Pessoal (1) > Canal Atual (2), ordenado por mais usados
    c.execute(
        """
        SELECT id, escopo, slug, categoria, corpo, usos,
               CASE escopo
                   WHEN 'pessoal' THEN 1
                   ELSE 2
               END AS prioridade
        FROM templates
        WHERE (escopo = 'pessoal' AND user_id = ?)
           OR (escopo = 'canal' AND channel_id = ? AND channel_id != '')
        ORDER BY usos DESC, prioridade ASC, slug ASC
        """,
        (user_id, channel_id or ""),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def buscar_top_templates(user_id: str, channel_id: str, limite: int = 4) -> list[dict]:
    rows = _listar_visiveis_sql(user_id, channel_id)
    return [
        {"id": r[0], "escopo": r[1], "slug": r[2], "categoria": r[3], "usos": r[5]}
        for r in rows[:limite]
    ]


def pesquisar_templates_dinamico(user_id: str, channel_id: str, termo: str = "") -> list[dict]:
    rows = _listar_visiveis_sql(user_id, channel_id)
    t_lower = termo.strip().lower()
    filtrados = []
    for r in rows:
        if not t_lower or t_lower in r[2].lower() or t_lower in r[3].lower():
            filtrados.append({"id": r[0], "escopo": r[1], "slug": r[2], "categoria": r[3], "usos": r[5]})
    return filtrados[:25]


def buscar_template_por_prefixo(user_id: str, channel_id: str, texto_completo: str):
    garantir_templates_iniciais(user_id)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        SELECT id, escopo, user_id, channel_id, slug, categoria, corpo,
               CASE escopo
                   WHEN 'pessoal' THEN 1
                   ELSE 2
               END AS prioridade
        FROM templates
        WHERE (escopo = 'pessoal' AND user_id = ?)
           OR (escopo = 'canal' AND channel_id = ? AND channel_id != '')
        ORDER BY LENGTH(slug) DESC, prioridade ASC
        """,
        (user_id, channel_id or ""),
    )
    rows = c.fetchall()
    conn.close()

    texto_lower = texto_completo.strip().lower()
    for r in rows:
        tpl = {
            "id": r[0],
            "escopo": r[1],
            "user_id": r[2],
            "channel_id": r[3],
            "slug": r[4],
            "categoria": r[5],
            "corpo": r[6],
        }
        slug_lower = tpl["slug"].lower()
        if texto_lower == slug_lower:
            return tpl, None
        if texto_lower.startswith(slug_lower + " "):
            arg_restante = texto_completo.strip()[len(tpl["slug"]) :].strip()
            return tpl, arg_restante

    return None, None


def incrementar_uso(template_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE templates SET usos = usos + 1 WHERE id = ?", (template_id,))
    conn.commit()
    conn.close()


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


# ==============================================================================
# 3. MODAIS (CONTEXTO DE CANAL + BOTÕES VERDES + ESCOPO PESSOAL/CANAL)
# ==============================================================================
def montar_view_busca_dinamica(user_id: str, ctx: dict, aviso_topo: str = None) -> dict:
    channel_id = ctx.get("channel_id", "")
    channel_name = ctx.get("channel_name", "")
    em_canal = is_canal_compartilhado(channel_id, channel_name)

    blocos = []

    if aviso_topo:
        blocos.append(
            {
                "type": "context",
                "elements": [{"type": "mrkdwn", "text": f"✓ {aviso_topo}"}],
            }
        )

    # Zona 1: Acesso rápido verde (1 clique - até 4 opções)
    top_templates = buscar_top_templates(user_id, channel_id, limite=4)
    if top_templates:
        botoes_rapidos = []
        for idx, t in enumerate(top_templates):
            icone = ICONES_ESCOPO.get(t["escopo"], "")
            label = f"{icone} {t['slug']}"[:24]
            botoes_rapidos.append(
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": label},
                    "style": "primary",
                    "action_id": f"btn_atalho_rapido_{idx}",
                    "value": str(t["id"]),
                }
            )
        blocos.extend(
            [
                {
                    "type": "context",
                    "elements": [{"type": "mrkdwn", "text": "*Acesso rápido (mais usados)*"}],
                },
                {
                    "type": "actions",
                    "elements": botoes_rapidos,
                },
            ]
        )

    # Zona 2: Busca com filtro em tempo real
    label_busca = (
        f"Buscar templates (👤 seus · 📍 #{channel_name})"
        if em_canal
        else "Buscar seus templates pessoais (👤)"
    )
    blocos.append(
        {
            "type": "input",
            "block_id": "blk_escolha",
            "label": {"type": "plain_text", "text": label_busca[:75]},
            "element": {
                "type": "external_select",
                "action_id": "sel_template_dinamico",
                "placeholder": {"type": "plain_text", "text": "Digite o nome ou categoria..."},
                "min_query_length": 0,
            },
        }
    )

    # Zona 3: Rodapé discreto
    blocos.extend(
        [
            {"type": "divider"},
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "+ Novo Template"},
                        "action_id": "btn_abrir_cadastro_modal",
                        "value": "novo",
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Listas de Opções"},
                        "action_id": "btn_abrir_opcoes_modal",
                        "value": json.dumps({"origem": "busca"}),
                    },
                ],
            },
        ]
    )

    return {
        "type": "modal",
        "callback_id": "modal_escolher_template",
        "private_metadata": json.dumps(ctx),
        "title": {"type": "plain_text", "text": "Templates ITSM"},
        "submit": {"type": "plain_text", "text": "Abrir"},
        "close": {"type": "plain_text", "text": "Fechar"},
        "blocks": blocos,
    }


def montar_view_cadastro(ctx: dict, template_editar: dict = None) -> dict:
    modo_edicao = template_editar is not None
    channel_id = ctx.get("channel_id", "")
    channel_name = ctx.get("channel_name", "")
    em_canal = is_canal_compartilhado(channel_id, channel_name)

    listas = obter_todas_listas_opcoes()
    tags_listas = ", ".join([f"`{{{{{k}}}}}`" for k in listas.keys()]) if listas else "_nenhuma_"

    cola_compacta = (
        "*Parâmetros:* `{{saudacao}}` · `{{data}}` · `{{link_jira}}` · `{{link_...}}`\n"
        f"*Listas:* {tags_listas} · *Livre:* `{{{{qualquer_nome}}}}`"
    )

    opcoes_escopo = [
        {"text": {"type": "plain_text", "text": "👤 Pessoal (só eu vejo)"}, "value": "pessoal"},
    ]
    if em_canal or (modo_edicao and template_editar["escopo"] == "canal"):
        nome_canal_label = f"#{channel_name}" if channel_name and channel_name != "directmessage" else "este canal"
        opcoes_escopo.append(
            {"text": {"type": "plain_text", "text": f"📍 Deste canal ({nome_canal_label})"[:75]}, "value": "canal"}
        )

    escopo_atual = template_editar["escopo"] if modo_edicao else "pessoal"
    opcao_inicial_escopo = next((o for o in opcoes_escopo if o["value"] == escopo_atual), opcoes_escopo[0])

    inp_slug = {
        "type": "plain_text_input",
        "action_id": "inp_slug",
        "placeholder": {"type": "plain_text", "text": "Ex: Validar Card"},
    }
    inp_categoria = {
        "type": "plain_text_input",
        "action_id": "inp_categoria",
        "placeholder": {"type": "plain_text", "text": "Ex: Validação, Mudanças, Incidentes"},
    }
    inp_corpo = {
        "type": "plain_text_input",
        "action_id": "inp_corpo",
        "multiline": True,
        "placeholder": {
            "type": "plain_text",
            "text": "{{saudacao}}! Pode validar o card {{link_jira}} por gentileza?",
        },
    }

    if modo_edicao:
        inp_slug["initial_value"] = template_editar["slug"]
        inp_categoria["initial_value"] = template_editar["categoria"]
        inp_corpo["initial_value"] = template_editar["corpo"]

    meta_opcoes = {"origem": "edicao", "template_id": template_editar["id"]} if modo_edicao else {"origem": "cadastro"}
    meta_modal = {
        **ctx,
        "template_id_edicao": template_editar["id"] if modo_edicao else None,
        "channel_id_original": template_editar.get("channel_id") if modo_edicao else None,
    }

    return {
        "type": "modal",
        "callback_id": "modal_salvar_template",
        "private_metadata": json.dumps(meta_modal),
        "title": {"type": "plain_text", "text": "Editar Template" if modo_edicao else "Novo Template"},
        "submit": {"type": "plain_text", "text": "Salvar"},
        "close": {"type": "plain_text", "text": "Fechar"},
        "blocks": [
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "← Voltar"},
                        "action_id": "btn_voltar_de_cadastro",
                        "value": str(template_editar["id"]) if modo_edicao else "busca",
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "+ Lista de Opções"},
                        "action_id": "btn_abrir_opcoes_modal",
                        "value": json.dumps(meta_opcoes),
                    },
                ],
            },
            {
                "type": "input",
                "block_id": "blk_escopo",
                "label": {"type": "plain_text", "text": "Visibilidade"},
                "element": {
                    "type": "static_select",
                    "action_id": "sel_escopo",
                    "options": opcoes_escopo,
                    "initial_option": opcao_inicial_escopo,
                },
            },
            {
                "type": "input",
                "block_id": "blk_slug",
                "label": {"type": "plain_text", "text": "Nome"},
                "element": inp_slug,
            },
            {
                "type": "input",
                "block_id": "blk_categoria",
                "label": {"type": "plain_text", "text": "Categoria"},
                "element": inp_categoria,
            },
            {
                "type": "input",
                "block_id": "blk_corpo",
                "label": {"type": "plain_text", "text": "Mensagem"},
                "element": inp_corpo,
            },
            {
                "type": "context",
                "elements": [{"type": "mrkdwn", "text": cola_compacta}],
            },
        ],
    }


def montar_view_cadastro_opcoes(ctx: dict, meta_origem: dict) -> dict:
    listas = obter_todas_listas_opcoes()
    resumo = "\n".join([f"• `{{{{{k}}}}}`: {', '.join(v)}" for k, v in listas.items()]) or "_Nenhuma cadastrada._"
    meta_modal = {**ctx, **meta_origem}

    return {
        "type": "modal",
        "callback_id": "modal_salvar_lista_opcoes",
        "private_metadata": json.dumps(meta_modal),
        "title": {"type": "plain_text", "text": "Listas de Opções"},
        "submit": {"type": "plain_text", "text": "Salvar"},
        "close": {"type": "plain_text", "text": "Fechar"},
        "blocks": [
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "← Voltar"},
                        "action_id": "btn_voltar_de_opcoes",
                        "value": json.dumps(meta_origem),
                    }
                ],
            },
            {
                "type": "input",
                "block_id": "blk_nome_lista",
                "label": {"type": "plain_text", "text": "Nome do parâmetro (sem chaves)"},
                "hint": {"type": "plain_text", "text": "Ex: ambiente (para usar {{ambiente}} no texto)"},
                "element": {
                    "type": "plain_text_input",
                    "action_id": "inp_nome_lista",
                    "placeholder": {"type": "plain_text", "text": "ambiente"},
                },
            },
            {
                "type": "input",
                "block_id": "blk_itens_lista",
                "label": {"type": "plain_text", "text": "Opções separadas por vírgula"},
                "element": {
                    "type": "plain_text_input",
                    "action_id": "inp_itens_lista",
                    "placeholder": {"type": "plain_text", "text": "Homologação, Produção, Sandbox"},
                },
            },
            {"type": "divider"},
            {
                "type": "context",
                "elements": [{"type": "mrkdwn", "text": "*Listas existentes:*\n" + resumo}],
            },
        ],
    }


def montar_view_preenchimento(template: dict, ctx: dict, valores_iniciais: dict = None) -> dict:
    valores_iniciais = valores_iniciais or {}
    todas_vars = extrair_variaveis(template["corpo"])
    vars_manuais = [v for v in todas_vars if v not in VARIAVEIS_AUTOMATICAS]
    listas_selecao = obter_todas_listas_opcoes()
    icone = ICONES_ESCOPO.get(template["escopo"], "")

    blocos = [
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "← Voltar"},
                    "action_id": "btn_voltar_busca",
                }
            ],
        },
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"{icone} *{template['slug']}*\n_{template['categoria']}_",
            },
            "accessory": {
                "type": "overflow",
                "action_id": "menu_gerenciar_template",
                "options": [
                    {
                        "text": {"type": "plain_text", "text": "Editar template"},
                        "value": json.dumps({"acao": "editar", "id": template["id"]}),
                    },
                    {
                        "text": {"type": "plain_text", "text": "Excluir template"},
                        "value": json.dumps({"acao": "excluir", "id": template["id"]}),
                    },
                ],
                "confirm": {
                    "title": {"type": "plain_text", "text": "Confirmar ação"},
                    "text": {"type": "mrkdwn", "text": "Deseja continuar com esta ação no template?"},
                    "confirm": {"type": "plain_text", "text": "Continuar"},
                    "deny": {"type": "plain_text", "text": "Cancelar"},
                },
            },
        },
        {"type": "divider"},
    ]

    for var in vars_manuais:
        valor_atual = valores_iniciais.get(var, "")
        label_bonita = var.replace("_", " ").capitalize()

        if var in listas_selecao:
            opcoes = [{"text": {"type": "plain_text", "text": item}, "value": item} for item in listas_selecao[var]]
            elemento = {
                "type": "static_select",
                "action_id": f"inp_{var}",
                "options": opcoes,
            }
            if valor_atual in listas_selecao[var]:
                elemento["initial_option"] = {"text": {"type": "plain_text", "text": valor_atual}, "value": valor_atual}
        else:
            elemento = {
                "type": "plain_text_input",
                "action_id": f"inp_{var}",
                "initial_value": valor_atual,
            }

        blocos.append(
            {
                "type": "input",
                "block_id": f"blk_{var}",
                "label": {"type": "plain_text", "text": label_bonita},
                "element": elemento,
            }
        )

    meta_modal = {**ctx, "template_id": template["id"]}

    return {
        "type": "modal",
        "callback_id": "modal_preencher_template",
        "private_metadata": json.dumps(meta_modal),
        "title": {"type": "plain_text", "text": template["slug"][:24]},
        "submit": {"type": "plain_text", "text": "Gerar Mensagem"},
        "close": {"type": "plain_text", "text": "Fechar"},
        "blocks": blocos,
    }


def montar_view_resultado_copia(template: dict, ctx: dict, texto_final: str, valores_brutos: dict) -> dict:
    incrementar_uso(template["id"])
    payload_editar = json.dumps({"id": template["id"], "valores": valores_brutos})

    botoes_topo = [
        {
            "type": "button",
            "text": {"type": "plain_text", "text": "← Voltar"},
            "action_id": "btn_voltar_de_resultado",
            "value": payload_editar,
        }
    ]

    if valores_brutos:
        botoes_topo.append(
            {
                "type": "button",
                "text": {"type": "plain_text", "text": "Alterar Valores"},
                "action_id": "btn_editar_no_modal",
                "value": payload_editar,
            }
        )

    blocos = [
        {"type": "actions", "elements": botoes_topo},
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"```\n{texto_final}\n```",
            },
            "accessory": {
                "type": "overflow",
                "action_id": "menu_gerenciar_template",
                "options": [
                    {
                        "text": {"type": "plain_text", "text": "Editar template"},
                        "value": json.dumps({"acao": "editar", "id": template["id"]}),
                    },
                    {
                        "text": {"type": "plain_text", "text": "Excluir template"},
                        "value": json.dumps({"acao": "excluir", "id": template["id"]}),
                    },
                ],
            },
        },
        {
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": "Clique no ícone de *copiar* no canto superior direito da caixa e cole (`Ctrl+V`) no chat.",
                }
            ],
        },
    ]

    return {
        "type": "modal",
        "callback_id": "modal_resultado_pronto",
        "private_metadata": json.dumps(ctx),
        "title": {"type": "plain_text", "text": "Mensagem Pronta"},
        "close": {"type": "plain_text", "text": "Fechar"},
        "blocks": blocos,
    }


def _extrair_contexto_view(view: dict) -> dict:
    try:
        meta = json.loads(view.get("private_metadata") or "{}")
        return {
            "channel_id": meta.get("channel_id", ""),
            "channel_name": meta.get("channel_name", ""),
        }
    except Exception:
        return {"channel_id": "", "channel_name": ""}


# ==============================================================================
# 4. LISTENERS DE COMANDOS, AUTOCOMPLETAR, MODAIS E AÇÕES
# ==============================================================================
@app.options("sel_template_dinamico")
def autocompletar_templates(ack, body, payload):
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body.get("view", {}))
    termo = payload.get("value", "")

    resultados = pesquisar_templates_dinamico(user_id, ctx["channel_id"], termo)
    opcoes = []
    for t in resultados:
        icone = ICONES_ESCOPO.get(t["escopo"], "")
        opcoes.append(
            {
                "text": {"type": "plain_text", "text": f"{icone} {t['slug']} — [{t['categoria']}]"[:75]},
                "value": str(t["id"]),
            }
        )
    ack(options=opcoes)


@app.command("/t")
def comando_principal(ack, body, client, respond):
    ack()
    user_id = body["user_id"]
    trigger_id = body["trigger_id"]
    ctx = {
        "channel_id": body.get("channel_id", ""),
        "channel_name": body.get("channel_name", ""),
    }
    texto_digitado = (body.get("text") or "").strip()

    if not texto_digitado:
        client.views_open(trigger_id=trigger_id, view=montar_view_busca_dinamica(user_id, ctx))
        return

    if texto_digitado.lower() == "novo":
        client.views_open(trigger_id=trigger_id, view=montar_view_cadastro(ctx))
        return

    if texto_digitado.lower() in ("opcoes", "parametros"):
        client.views_open(trigger_id=trigger_id, view=montar_view_cadastro_opcoes(ctx, {"origem": "busca"}))
        return

    template, arg_rapido = buscar_template_por_prefixo(user_id, ctx["channel_id"], texto_digitado)
    if not template:
        respond(f"Nenhum template `{texto_digitado}` encontrado aqui. Digite `/t` para abrir sua biblioteca.")
        return

    todas_vars = extrair_variaveis(template["corpo"])
    vars_manuais = [v for v in todas_vars if v not in VARIAVEIS_AUTOMATICAS]

    if arg_rapido and len(vars_manuais) == 1:
        var_unica = vars_manuais[0]
        valido, resultado = normalizar_e_validar_campo(var_unica, arg_rapido)
        if valido:
            valores = obter_valores_automaticos(client, user_id)
            valores[var_unica] = resultado
            ok, texto_final = renderizar_mensagem(template["corpo"], valores)
            if ok:
                client.views_open(
                    trigger_id=trigger_id,
                    view=montar_view_resultado_copia(template, ctx, texto_final, {var_unica: arg_rapido}),
                )
                return

    if not vars_manuais:
        valores = obter_valores_automaticos(client, user_id)
        ok, texto_final = renderizar_mensagem(template["corpo"], valores)
        client.views_open(
            trigger_id=trigger_id,
            view=montar_view_resultado_copia(template, ctx, texto_final, {}),
        )
        return

    iniciais = {vars_manuais[0]: arg_rapido} if arg_rapido else {}
    client.views_open(
        trigger_id=trigger_id,
        view=montar_view_preenchimento(template, ctx, iniciais),
    )


# --- Atalhos Rápidos Verdes da Tela Inicial ---
@app.action(re.compile(r"^btn_atalho_rapido_\d+$"))
def acao_atalho_rapido(ack, body, client):
    ack()
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body["view"])
    template_id = int(body["actions"][0]["value"])
    template = buscar_template_por_id(template_id)
    if not template:
        return

    vars_manuais = [v for v in extrair_variaveis(template["corpo"]) if v not in VARIAVEIS_AUTOMATICAS]
    if not vars_manuais:
        valores = obter_valores_automaticos(client, user_id)
        _, texto_final = renderizar_mensagem(template["corpo"], valores)
        client.views_update(
            view_id=body["view"]["id"],
            view=montar_view_resultado_copia(template, ctx, texto_final, {}),
        )
        return

    client.views_update(
        view_id=body["view"]["id"],
        view=montar_view_preenchimento(template, ctx),
    )


# --- Menu Overflow "..." (Editar ou Excluir Template) ---
@app.action("menu_gerenciar_template")
def acao_menu_overflow(ack, body, client):
    ack()
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body["view"])
    selecao = json.loads(body["actions"][0]["selected_option"]["value"])
    acao = selecao["acao"]
    template_id = int(selecao["id"])
    template = buscar_template_por_id(template_id)

    if acao == "editar" and template:
        client.views_update(view_id=body["view"]["id"], view=montar_view_cadastro(ctx, template))
    elif acao == "excluir" and template:
        nome_excluido = template["slug"]
        excluir_template_por_id(template_id)
        client.views_update(
            view_id=body["view"]["id"],
            view=montar_view_busca_dinamica(user_id, ctx, aviso_topo=f"Template *{nome_excluido}* excluído."),
        )


# --- Navegação: Voltar e Abrir Telas ---
@app.action("btn_voltar_busca")
def acao_voltar_busca(ack, body, client):
    ack()
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body["view"])
    client.views_update(view_id=body["view"]["id"], view=montar_view_busca_dinamica(user_id, ctx))


@app.action("btn_voltar_de_cadastro")
def acao_voltar_de_cadastro(ack, body, client):
    ack()
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body["view"])
    valor = body["actions"][0].get("value", "busca")
    if valor and valor != "busca" and valor.isdigit():
        template = buscar_template_por_id(int(valor))
        if template:
            vars_manuais = [v for v in extrair_variaveis(template["corpo"]) if v not in VARIAVEIS_AUTOMATICAS]
            if vars_manuais:
                client.views_update(view_id=body["view"]["id"], view=montar_view_preenchimento(template, ctx))
                return
    client.views_update(view_id=body["view"]["id"], view=montar_view_busca_dinamica(user_id, ctx))


@app.action("btn_voltar_de_opcoes")
def acao_voltar_de_opcoes(ack, body, client):
    ack()
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body["view"])
    meta = json.loads(body["actions"][0].get("value") or '{"origem": "busca"}')
    origem = meta.get("origem", "busca")

    if origem == "cadastro":
        view_destino = montar_view_cadastro(ctx)
    elif origem == "edicao" and meta.get("template_id"):
        template = buscar_template_por_id(int(meta["template_id"]))
        view_destino = montar_view_cadastro(ctx, template) if template else montar_view_busca_dinamica(user_id, ctx)
    else:
        view_destino = montar_view_busca_dinamica(user_id, ctx)

    client.views_update(view_id=body["view"]["id"], view=view_destino)


@app.action("btn_voltar_de_resultado")
def acao_voltar_de_resultado(ack, body, client):
    ack()
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(body["view"])
    dados = json.loads(body["actions"][0]["value"])
    template = buscar_template_por_id(int(dados["id"]))
    if template and dados.get("valores"):
        client.views_update(
            view_id=body["view"]["id"],
            view=montar_view_preenchimento(template, ctx, dados["valores"]),
        )
    else:
        client.views_update(view_id=body["view"]["id"], view=montar_view_busca_dinamica(user_id, ctx))


@app.action("btn_abrir_cadastro_modal")
def acao_abrir_cadastro_no_modal(ack, body, client):
    ack()
    ctx = _extrair_contexto_view(body["view"])
    client.views_update(view_id=body["view"]["id"], view=montar_view_cadastro(ctx))


@app.action("btn_abrir_opcoes_modal")
def acao_abrir_opcoes_no_modal(ack, body, client):
    ack()
    ctx = _extrair_contexto_view(body["view"])
    meta_origem = json.loads(body["actions"][0].get("value") or '{"origem": "busca"}')
    client.views_update(view_id=body["view"]["id"], view=montar_view_cadastro_opcoes(ctx, meta_origem))


# --- Submissão de Modais ---
@app.view("modal_salvar_lista_opcoes")
def handle_salvar_lista_opcoes(ack, body, view):
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(view)
    meta = json.loads(view.get("private_metadata") or '{"origem": "busca"}')
    valores = view["state"]["values"]
    nome = valores["blk_nome_lista"]["inp_nome_lista"]["value"]
    itens_brutos = valores["blk_itens_lista"]["inp_itens_lista"]["value"]

    if not re.match(r"^[a-zA-Z0-9_]+$", nome.strip()):
        ack(
            response_action="errors",
            errors={"blk_nome_lista": "Use apenas letras, números ou underline (sem espaços)."},
        )
        return

    opcoes = [item.strip() for item in itens_brutos.split(",") if item.strip()]
    if len(opcoes) < 1:
        ack(response_action="errors", errors={"blk_itens_lista": "Informe pelo menos uma opção."})
        return

    salvar_lista_opcoes(nome, opcoes)
    origem = meta.get("origem", "busca")
    if origem == "cadastro":
        destino = montar_view_cadastro(ctx)
    elif origem == "edicao" and meta.get("template_id"):
        template = buscar_template_por_id(int(meta["template_id"]))
        destino = montar_view_cadastro(ctx, template) if template else montar_view_busca_dinamica(user_id, ctx)
    else:
        destino = montar_view_busca_dinamica(user_id, ctx)

    ack(response_action="update", view=destino)


@app.view("modal_salvar_template")
def handle_salvar_template(ack, body, view):
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(view)
    meta = json.loads(view.get("private_metadata") or "{}")
    template_id_edicao = meta.get("template_id_edicao")

    valores = view["state"]["values"]
    escopo = valores["blk_escopo"]["sel_escopo"]["selected_option"]["value"]
    slug = valores["blk_slug"]["inp_slug"]["value"]
    categoria = valores["blk_categoria"]["inp_categoria"]["value"]
    corpo = valores["blk_corpo"]["inp_corpo"]["value"]

    nome_limpo = re.sub(r"\s+", " ", slug.strip())
    if not nome_limpo or nome_limpo.lower() in ("novo", "opcoes", "parametros"):
        ack(
            response_action="errors",
            errors={"blk_slug": "Informe um nome válido (evite palavras reservadas como 'novo' ou 'opcoes')."},
        )
        return

    channel_alvo = meta.get("channel_id_original") or ctx.get("channel_id", "")
    if escopo == "canal" and not channel_alvo:
        ack(
            response_action="errors",
            errors={"blk_escopo": "Abra o comando /t dentro de um canal para criar um template de canal."},
        )
        return

    ok, resultado = salvar_template(
        user_id,
        channel_alvo,
        escopo,
        nome_limpo,
        categoria,
        corpo,
        template_id_edicao=template_id_edicao,
    )
    if not ok:
        ack(response_action="errors", errors={"blk_slug": resultado})
        return

    acao_texto = "atualizado" if template_id_edicao else "salvo"
    icone = ICONES_ESCOPO.get(escopo, "")
    ack(
        response_action="update",
        view=montar_view_busca_dinamica(user_id, ctx, aviso_topo=f"Template {icone} *{resultado}* {acao_texto}."),
    )


@app.view("modal_escolher_template")
def handle_escolher_template(ack, body, view, client):
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(view)
    selecionado = view["state"]["values"]["blk_escolha"]["sel_template_dinamico"].get("selected_option")
    if not selecionado:
        ack(response_action="errors", errors={"blk_escolha": "Selecione um template da lista."})
        return

    template = buscar_template_por_id(int(selecionado["value"]))
    vars_manuais = [v for v in extrair_variaveis(template["corpo"]) if v not in VARIAVEIS_AUTOMATICAS]

    if not vars_manuais:
        valores = obter_valores_automaticos(client, user_id)
        _, texto_final = renderizar_mensagem(template["corpo"], valores)
        ack(response_action="update", view=montar_view_resultado_copia(template, ctx, texto_final, {}))
        return

    ack(response_action="update", view=montar_view_preenchimento(template, ctx))


@app.view("modal_preencher_template")
def handle_preencher_template(ack, body, view, client):
    user_id = body["user"]["id"]
    ctx = _extrair_contexto_view(view)
    meta = json.loads(view["private_metadata"])
    template = buscar_template_por_id(int(meta["template_id"]))
    estado = view["state"]["values"]

    erros = {}
    valores_validados = obter_valores_automaticos(client, user_id)
    valores_brutos = {}

    for block_id, campos in estado.items():
        if not block_id.startswith("blk_"):
            continue
        nome_var = block_id.replace("blk_", "", 1)
        dados_campo = campos[f"inp_{nome_var}"]

        if dados_campo["type"] == "static_select":
            selecionado = dados_campo.get("selected_option")
            valor_bruto = selecionado["value"] if selecionado else ""
        else:
            valor_bruto = dados_campo.get("value") or ""

        valores_brutos[nome_var] = valor_bruto
        ok, resultado = normalizar_e_validar_campo(nome_var, valor_bruto)
        if not ok:
            erros[block_id] = resultado
        else:
            valores_validados[nome_var] = resultado

    if erros:
        ack(response_action="errors", errors=erros)
        return

    ok_render, texto_final = renderizar_mensagem(template["corpo"], valores_validados)
    if not ok_render:
        ack(response_action="errors", errors={list(estado.keys())[0]: texto_final})
        return

    ack(
        response_action="update",
        view=montar_view_resultado_copia(template, ctx, texto_final, valores_brutos),
    )


@app.action("btn_editar_no_modal")
def acao_editar_no_modal(ack, body, client):
    ack()
    ctx = _extrair_contexto_view(body["view"])
    dados = json.loads(body["actions"][0]["value"])
    template = buscar_template_por_id(int(dados["id"]))
    client.views_update(
        view_id=body["view"]["id"],
        view=montar_view_preenchimento(template, ctx, dados["valores"]),
    )


if __name__ == "__main__":
    init_db()
    print("Slack Template Bot (Pessoal + Canal) rodando!")
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    handler.start()