"""Camada de banco de dados (SQLite): templates (snippets/lembretes), demandas, listas e fluxos."""
import json
import re
import sqlite3

from .config import DB_PATH

TIPOS = ("snippet", "lembrete")
SEPARADOR_DEMANDA = " › "


def _conn():
    return sqlite3.connect(DB_PATH)


# ==============================================================================
# INICIALIZAÇÃO E MIGRAÇÕES
# ==============================================================================
def init_db():
    conn = _conn()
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
    # Tipo do item: 'snippet' (mensagem para copiar) ou 'lembrete' (nota de processo, só leitura)
    if "tipo" not in colunas_existentes:
        c.execute("ALTER TABLE templates ADD COLUMN tipo TEXT NOT NULL DEFAULT 'snippet'")
    # Demanda (tipo/subtipo) à qual o item pertence. Só itens de canal; pessoais ficam NULL.
    if "demanda_id" not in colunas_existentes:
        c.execute("ALTER TABLE templates ADD COLUMN demanda_id INTEGER")

    # Correção de dados legados: user_id/channel_id nunca devem ser NULL (ver agents.md)
    c.execute("UPDATE templates SET user_id = '' WHERE user_id IS NULL")
    c.execute("UPDATE templates SET channel_id = '' WHERE channel_id IS NULL")

    # Árvore de demandas por canal (ex: Aprovações -> GCT). parent_id NULL = nível 1. Máx. 2 níveis.
    c.execute("""
        CREATE TABLE IF NOT EXISTS demandas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT NOT NULL,
            parent_id INTEGER REFERENCES demandas(id),
            nome TEXT NOT NULL,
            ordem INTEGER NOT NULL DEFAULT 0
        )
    """)

    # Fluxos automáticos: o bot lê mensagens novas do canal e responde/sugere um snippet.
    c.execute("""
        CREATE TABLE IF NOT EXISTS fluxos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT NOT NULL,
            nome TEXT NOT NULL,
            projetos_json TEXT NOT NULL DEFAULT '[]',
            palavras_json TEXT NOT NULL DEFAULT '[]',
            template_id INTEGER NOT NULL,
            modo TEXT NOT NULL DEFAULT 'sugerir',
            ativo INTEGER NOT NULL DEFAULT 1,
            criado_por TEXT NOT NULL DEFAULT '',
            usos INTEGER NOT NULL DEFAULT 0
        )
    """)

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

    # Migração: itens de canal sem demanda ganham uma demanda de nível 1 com o nome da categoria
    c.execute(
        "SELECT id, channel_id, categoria FROM templates "
        "WHERE escopo = 'canal' AND channel_id != '' AND demanda_id IS NULL"
    )
    for tpl_id, ch_id, categoria in c.fetchall():
        demanda_id = _obter_ou_criar_demanda(c, ch_id, (categoria or "Geral").strip() or "Geral")
        c.execute("UPDATE templates SET demanda_id = ? WHERE id = ?", (demanda_id, tpl_id))

    c.execute("SELECT COUNT(*) FROM listas_opcoes")
    if c.fetchone()[0] == 0:
        iniciais = [
            ("projeto", json.dumps(["Portal ITSM", "App Mobile", "Core Banking", "Infraestrutura"])),
            ("urgente", json.dumps(["Não", "Sim"])),
        ]
        c.executemany("INSERT INTO listas_opcoes (nome, opcoes_json) VALUES (?, ?)", iniciais)

    conn.commit()
    conn.close()


# ==============================================================================
# DEMANDAS (árvore por canal, máx. 2 níveis)
# ==============================================================================
def _obter_ou_criar_demanda(c, channel_id: str, nome: str, parent_id: int = None) -> int:
    """Retorna o id da demanda (case-insensitive) no canal/nível; cria se não existir."""
    c.execute(
        "SELECT id FROM demandas WHERE channel_id = ? AND parent_id IS ? AND LOWER(nome) = LOWER(?)",
        (channel_id, parent_id, nome),
    )
    row = c.fetchone()
    if row:
        return row[0]
    c.execute(
        "INSERT INTO demandas (channel_id, parent_id, nome) VALUES (?, ?, ?)",
        (channel_id, parent_id, nome),
    )
    return c.lastrowid


def criar_demanda_por_caminho(channel_id: str, caminho: str) -> tuple[bool, object]:
    """Cria (ou reaproveita) 'Aprovações > GCT'. Retorna (True, id) ou (False, mensagem)."""
    partes = [p.strip() for p in re.split(r"\s*(?:>|›|/)\s*", caminho or "") if p.strip()]
    if not partes:
        return False, "Informe o nome da demanda."
    if len(partes) > 2:
        return False, "Use no máximo 2 níveis (ex: Aprovações > GCT)."
    if any(len(p) > 40 for p in partes):
        return False, "Cada nível pode ter no máximo 40 caracteres."
    conn = _conn()
    c = conn.cursor()
    pai = _obter_ou_criar_demanda(c, channel_id, partes[0])
    alvo = _obter_ou_criar_demanda(c, channel_id, partes[1], pai) if len(partes) == 2 else pai
    conn.commit()
    conn.close()
    return True, alvo


def listar_demandas(channel_id: str, parent_id: int = None) -> list[dict]:
    """Lista as demandas de um canal em um nível (parent_id None = nível 1)."""
    conn = _conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, nome FROM demandas WHERE channel_id = ? AND parent_id IS ? ORDER BY ordem, LOWER(nome)",
        (channel_id, parent_id),
    )
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "nome": r[1]} for r in rows]


def arvore_demandas(channel_id: str) -> list[dict]:
    """[{id, nome, filhos: [{id, nome}]}] do canal, para menus agrupados."""
    return [{**d, "filhos": listar_demandas(channel_id, d["id"])} for d in listar_demandas(channel_id)]


def buscar_demanda(demanda_id: int):
    if not demanda_id:
        return None
    conn = _conn()
    c = conn.cursor()
    c.execute("SELECT id, channel_id, parent_id, nome FROM demandas WHERE id = ?", (demanda_id,))
    row = c.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "channel_id": row[1], "parent_id": row[2], "nome": row[3]}


def caminho_demanda(demanda_id: int) -> str:
    d = buscar_demanda(demanda_id)
    if not d:
        return ""
    if d["parent_id"]:
        pai = buscar_demanda(d["parent_id"])
        if pai:
            return f"{pai['nome']}{SEPARADOR_DEMANDA}{d['nome']}"
    return d["nome"]


def excluir_demanda(demanda_id: int) -> tuple[bool, str]:
    conn = _conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM demandas WHERE parent_id = ?", (demanda_id,))
    if c.fetchone()[0]:
        conn.close()
        return False, "Exclua ou mova os subtipos antes."
    c.execute("SELECT COUNT(*) FROM templates WHERE demanda_id = ?", (demanda_id,))
    if c.fetchone()[0]:
        conn.close()
        return False, "Ainda há snippets ou lembretes nesta demanda."
    c.execute("DELETE FROM demandas WHERE id = ?", (demanda_id,))
    conn.commit()
    conn.close()
    return True, "ok"


def itens_da_demanda(demanda_id: int) -> dict:
    """Retorna {'lembretes': [...], 'snippets': [...]} de uma demanda."""
    conn = _conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, tipo, slug, corpo FROM templates WHERE demanda_id = ? ORDER BY usos DESC, LOWER(slug)",
        (demanda_id,),
    )
    rows = c.fetchall()
    conn.close()
    itens = {"lembretes": [], "snippets": []}
    for r in rows:
        item = {"id": r[0], "tipo": r[1], "slug": r[2], "corpo": r[3]}
        itens["lembretes" if r[1] == "lembrete" else "snippets"].append(item)
    return itens


def demandas_com_itens(channel_id: str, tipo: str) -> set[int]:
    """Ids das demandas do canal que têm itens do tipo (incluindo o pai de um subtipo com itens)."""
    conn = _conn()
    c = conn.cursor()
    c.execute(
        "SELECT DISTINCT t.demanda_id, d.parent_id FROM templates t JOIN demandas d ON d.id = t.demanda_id "
        "WHERE t.escopo = 'canal' AND t.channel_id = ? AND t.tipo = ?",
        (channel_id, tipo),
    )
    ids = set()
    for demanda_id, parent_id in c.fetchall():
        ids.add(demanda_id)
        if parent_id:
            ids.add(parent_id)
    conn.close()
    return ids


def contar_itens_por_demanda(channel_id: str) -> dict[int, int]:
    conn = _conn()
    c = conn.cursor()
    c.execute(
        "SELECT demanda_id, COUNT(*) FROM templates WHERE escopo = 'canal' AND channel_id = ? "
        "AND demanda_id IS NOT NULL GROUP BY demanda_id",
        (channel_id,),
    )
    rows = dict(c.fetchall())
    conn.close()
    return rows


# ==============================================================================
# LISTAS DE OPÇÕES
# ==============================================================================
def salvar_lista_opcoes(nome: str, opcoes: list[str]):
    nome_limpo = re.sub(r"[^a-z0-9_]", "", nome.lower().strip())
    opcoes_limpas = [o.strip() for o in opcoes if o.strip()]
    conn = _conn()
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
    conn = _conn()
    c = conn.cursor()
    c.execute("SELECT nome, opcoes_json FROM listas_opcoes ORDER BY nome ASC")
    rows = c.fetchall()
    conn.close()
    return {r[0]: json.loads(r[1]) for r in rows}


# ==============================================================================
# TEMPLATES (snippets e lembretes)
# ==============================================================================
_USUARIOS_INICIALIZADOS: set[str] = set()  # cache em memória: evita 1 consulta por listagem


def garantir_templates_iniciais(user_id: str):
    if user_id in _USUARIOS_INICIALIZADOS:
        return
    _USUARIOS_INICIALIZADOS.add(user_id)
    conn = _conn()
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
    tipo: str = "snippet",
    demanda_id: int = None,
) -> tuple[bool, str]:
    nome_limpo = re.sub(r"\s+", " ", slug.strip())
    owner_user = user_id if escopo == "pessoal" else ""
    owner_channel = channel_id if escopo == "canal" else ""
    tipo = tipo if tipo in TIPOS else "snippet"
    # Regra: só itens de canal são organizados por demanda; lembretes só existem em canal.
    if escopo != "canal":
        demanda_id = None
        tipo = "snippet"

    conn = _conn()
    c = conn.cursor()

    if template_id_edicao:
        duplicado = _verificar_duplicidade_escopo(
            c, escopo, owner_user, owner_channel, nome_limpo, ignorar_id=template_id_edicao
        )
        if duplicado:
            conn.close()
            return False, f"Já existe um item '{nome_limpo}' neste mesmo escopo."

        c.execute(
            """
            UPDATE templates
            SET escopo = ?, user_id = ?, channel_id = ?, slug = ?, categoria = ?, corpo = ?,
                tipo = ?, demanda_id = ?
            WHERE id = ?
            """,
            (escopo, owner_user, owner_channel, nome_limpo, categoria.strip(), corpo.strip(),
             tipo, demanda_id, template_id_edicao),
        )
        conn.commit()
        conn.close()
        return True, nome_limpo

    existente = _verificar_duplicidade_escopo(c, escopo, owner_user, owner_channel, nome_limpo)
    if existente:
        c.execute(
            "UPDATE templates SET slug = ?, categoria = ?, corpo = ?, tipo = ?, demanda_id = ? WHERE id = ?",
            (nome_limpo, categoria.strip(), corpo.strip(), tipo, demanda_id, existente[0]),
        )
    else:
        c.execute(
            """
            INSERT INTO templates (escopo, user_id, channel_id, slug, categoria, corpo, usos, tipo, demanda_id)
            VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (escopo, owner_user, owner_channel, nome_limpo, categoria.strip(), corpo.strip(), tipo, demanda_id),
        )

    conn.commit()
    conn.close()
    return True, nome_limpo


def excluir_template_por_id(template_id: int):
    conn = _conn()
    c = conn.cursor()
    c.execute("DELETE FROM templates WHERE id = ?", (template_id,))
    c.execute("UPDATE fluxos SET ativo = 0 WHERE template_id = ?", (template_id,))
    conn.commit()
    conn.close()


def buscar_template_por_id(template_id: int):
    conn = _conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, escopo, user_id, channel_id, slug, categoria, corpo, tipo, demanda_id "
        "FROM templates WHERE id = ?",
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
        "tipo": row[7] or "snippet",
        "demanda_id": row[8],
    }


def _listar_visiveis_sql(user_id: str, channel_id: str) -> list[tuple]:
    """Linhas: (id, escopo, slug, categoria, corpo, usos, prioridade, tipo, demanda_id).
    Itens do canal vêm antes dos pessoais; dentro de cada grupo, os mais usados primeiro."""
    garantir_templates_iniciais(user_id)
    conn = _conn()
    c = conn.cursor()
    # Prioridade: Canal atual (1) > Pessoal (2), depois os mais usados
    c.execute(
        """
        SELECT id, escopo, slug, categoria, corpo, usos,
               CASE escopo
                   WHEN 'canal' THEN 1
                   ELSE 2
               END AS prioridade,
               tipo, demanda_id
        FROM templates
        WHERE (escopo = 'pessoal' AND user_id = ?)
           OR (escopo = 'canal' AND channel_id = ? AND channel_id != '')
        ORDER BY prioridade ASC, usos DESC, slug ASC
        """,
        (user_id, channel_id or ""),
    )
    rows = c.fetchall()
    conn.close()
    return rows


def _row_para_resumo(r) -> dict:
    return {"id": r[0], "escopo": r[1], "slug": r[2], "categoria": r[3], "usos": r[5],
            "tipo": r[7] or "snippet", "demanda_id": r[8]}


def buscar_top_templates(user_id: str, channel_id: str, limite: int = 4) -> list[dict]:
    """Os mais usados (somente snippets; lembretes não são copiáveis)."""
    rows = [r for r in _listar_visiveis_sql(user_id, channel_id) if (r[7] or "snippet") == "snippet"]
    return [_row_para_resumo(r) for r in rows[:limite]]


def pesquisar_templates_dinamico(user_id: str, channel_id: str, termo: str = "", limite: int = 50,
                                 tipo: str = None) -> list[dict]:
    rows = _listar_visiveis_sql(user_id, channel_id)
    if tipo:
        rows = [r for r in rows if (r[7] or "snippet") == tipo]
    t_lower = termo.strip().lower()
    filtrados = []
    for r in rows:
        if not t_lower or t_lower in r[2].lower() or t_lower in r[3].lower():
            filtrados.append(_row_para_resumo(r))
    return filtrados[:limite]


def listar_snippets_canal(channel_id: str) -> list[dict]:
    conn = _conn()
    c = conn.cursor()
    c.execute(
        "SELECT id, slug, demanda_id FROM templates WHERE escopo = 'canal' AND channel_id = ? "
        "AND tipo = 'snippet' ORDER BY LOWER(slug)",
        (channel_id,),
    )
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "slug": r[1], "demanda_id": r[2]} for r in rows]


def buscar_template_por_prefixo(user_id: str, channel_id: str, texto_completo: str, tipo: str = "snippet"):
    garantir_templates_iniciais(user_id)
    conn = _conn()
    c = conn.cursor()
    c.execute(
        """
        SELECT id, escopo, user_id, channel_id, slug, categoria, corpo,
               CASE escopo
                   WHEN 'canal' THEN 1
                   ELSE 2
               END AS prioridade,
               tipo, demanda_id
        FROM templates
        WHERE ((escopo = 'pessoal' AND user_id = ?)
           OR (escopo = 'canal' AND channel_id = ? AND channel_id != ''))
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
            "tipo": r[8] or "snippet",
            "demanda_id": r[9],
        }
        if tipo and tpl["tipo"] != tipo:
            continue
        slug_lower = tpl["slug"].lower()
        if texto_lower == slug_lower:
            return tpl, None
        if texto_lower.startswith(slug_lower + " "):
            arg_restante = texto_completo.strip()[len(tpl["slug"]) :].strip()
            return tpl, arg_restante

    return None, None


def incrementar_uso(template_id: int):
    conn = _conn()
    c = conn.cursor()
    c.execute("UPDATE templates SET usos = usos + 1 WHERE id = ?", (template_id,))
    conn.commit()
    conn.close()


# ==============================================================================
# FLUXOS AUTOMÁTICOS
# ==============================================================================
def _row_fluxo(r) -> dict:
    return {
        "id": r[0],
        "channel_id": r[1],
        "nome": r[2],
        "projetos": json.loads(r[3] or "[]"),
        "palavras": json.loads(r[4] or "[]"),
        "template_id": r[5],
        "modo": r[6],
        "ativo": bool(r[7]),
        "criado_por": r[8],
        "usos": r[9],
    }


_COLS_FLUXO = "id, channel_id, nome, projetos_json, palavras_json, template_id, modo, ativo, criado_por, usos"


def listar_fluxos(channel_id: str, apenas_ativos: bool = False) -> list[dict]:
    conn = _conn()
    c = conn.cursor()
    sql = f"SELECT {_COLS_FLUXO} FROM fluxos WHERE channel_id = ?"
    if apenas_ativos:
        sql += " AND ativo = 1"
    c.execute(sql + " ORDER BY LOWER(nome)", (channel_id,))
    rows = c.fetchall()
    conn.close()
    return [_row_fluxo(r) for r in rows]


def buscar_fluxo(fluxo_id: int):
    conn = _conn()
    c = conn.cursor()
    c.execute(f"SELECT {_COLS_FLUXO} FROM fluxos WHERE id = ?", (fluxo_id,))
    row = c.fetchone()
    conn.close()
    return _row_fluxo(row) if row else None


def salvar_fluxo(channel_id: str, nome: str, projetos: list[str], palavras: list[str], template_id: int,
                 modo: str, criado_por: str, fluxo_id: int = None, ativo: bool = True) -> int:
    modo = modo if modo in ("sugerir", "responder") else "sugerir"
    dados = (nome.strip(), json.dumps(projetos, ensure_ascii=False), json.dumps(palavras, ensure_ascii=False),
             template_id, modo, 1 if ativo else 0)
    conn = _conn()
    c = conn.cursor()
    if fluxo_id:
        c.execute(
            "UPDATE fluxos SET nome = ?, projetos_json = ?, palavras_json = ?, template_id = ?, modo = ?, ativo = ? "
            "WHERE id = ?",
            (*dados, fluxo_id),
        )
    else:
        c.execute(
            "INSERT INTO fluxos (nome, projetos_json, palavras_json, template_id, modo, ativo, channel_id, criado_por) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (*dados, channel_id, criado_por),
        )
        fluxo_id = c.lastrowid
    conn.commit()
    conn.close()
    return fluxo_id


def alternar_fluxo(fluxo_id: int) -> bool:
    conn = _conn()
    c = conn.cursor()
    c.execute("UPDATE fluxos SET ativo = 1 - ativo WHERE id = ?", (fluxo_id,))
    c.execute("SELECT ativo FROM fluxos WHERE id = ?", (fluxo_id,))
    row = c.fetchone()
    conn.commit()
    conn.close()
    return bool(row and row[0])


def excluir_fluxo(fluxo_id: int):
    conn = _conn()
    c = conn.cursor()
    c.execute("DELETE FROM fluxos WHERE id = ?", (fluxo_id,))
    conn.commit()
    conn.close()


def incrementar_uso_fluxo(fluxo_id: int):
    conn = _conn()
    c = conn.cursor()
    c.execute("UPDATE fluxos SET usos = usos + 1 WHERE id = ?", (fluxo_id,))
    conn.commit()
    conn.close()
