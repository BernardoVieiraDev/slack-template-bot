"""Camada de banco de dados (SQLite)."""
import json
import re
import sqlite3

from .config import DB_PATH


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
    # Tipo do item: 'snippet' (mensagem para copiar) ou 'lembrete' (nota de processo, só leitura)
    if "tipo" not in colunas_existentes:
        c.execute("ALTER TABLE templates ADD COLUMN tipo TEXT NOT NULL DEFAULT 'snippet'")
    # Demanda (tipo/subtipo) à qual o item pertence. Só usado em itens de canal; pessoais ficam NULL.
    if "demanda_id" not in colunas_existentes:
        c.execute("ALTER TABLE templates ADD COLUMN demanda_id INTEGER")

    # Correção de dados legados: user_id/channel_id nunca devem ser NULL (ver agents.md)
    c.execute("UPDATE templates SET user_id = '' WHERE user_id IS NULL")
    c.execute("UPDATE templates SET channel_id = '' WHERE channel_id IS NULL")

    # Árvore de demandas por canal (ex: Aprovações -> GCT). parent_id NULL = nível 1.
    c.execute("""
        CREATE TABLE IF NOT EXISTS demandas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id TEXT NOT NULL,
            parent_id INTEGER REFERENCES demandas(id),
            nome TEXT NOT NULL,
            ordem INTEGER NOT NULL DEFAULT 0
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


def listar_demandas(channel_id: str, parent_id: int = None) -> list[dict]:
    """Lista as demandas de um canal em um nível (parent_id None = nível 1)."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT id, nome FROM demandas WHERE channel_id = ? AND parent_id IS ? ORDER BY ordem, nome",
        (channel_id, parent_id),
    )
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "nome": r[1]} for r in rows]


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
