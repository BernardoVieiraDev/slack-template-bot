"""Builders de modais (Block Kit). Funções puras que retornam payloads para views.open/push/update.

Navegação: cada tela guarda em private_metadata o contexto (canal), a sua própria descrição
(`tela`) e a `pilha` de descrições das telas abaixo dela (modais empilhados, máx. 3 no Slack).
Por isso as telas não têm botões "← Voltar": o fechar de um modal empilhado já volta.
"""
import json

from .config import ICONES_ESCOPO
from .db import (
    arvore_demandas,
    buscar_demanda,
    buscar_top_templates,
    buscar_template_por_id,
    caminho_demanda,
    contar_itens_por_demanda,
    incrementar_uso,
    itens_da_demanda,
    listar_fluxos,
    listar_snippets_canal,
    obter_todas_listas_opcoes,
)
from .motor import VARIAVEIS_AUTOMATICAS, extrair_variaveis, is_canal_compartilhado

ICONE_TIPO = {"snippet": "📋", "lembrete": "📌"}
MAX_PILHA = 3  # limite do Slack para views empilhadas


# ==============================================================================
# HELPERS
# ==============================================================================
def _txt(texto: str, limite: int = 75) -> dict:
    return {"type": "plain_text", "text": (texto or " ")[:limite], "emoji": True}


def _opcao(texto: str, valor: str) -> dict:
    return {"text": _txt(texto), "value": str(valor)[:150]}


def _meta(ctx: dict, tela: dict, **extra) -> str:
    dados = {
        "channel_id": ctx.get("channel_id", ""),
        "channel_name": ctx.get("channel_name", ""),
        "pilha": ctx.get("pilha") or [],
        "tela": tela,
        **extra,
    }
    return json.dumps(dados, ensure_ascii=False)


def _fechar(ctx: dict) -> dict:
    return _txt("Voltar" if ctx.get("pilha") else "Fechar", 24)


def _aviso(blocos: list, aviso: str = None):
    if aviso:
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": aviso}]})


def _overflow_item(template_id: int) -> dict:
    return {
        "type": "overflow",
        "action_id": "menu_gerenciar_template",
        "options": [
            _opcao("✏️ Editar", json.dumps({"acao": "editar", "id": template_id})),
            _opcao("🗑️ Excluir", json.dumps({"acao": "excluir", "id": template_id})),
        ],
    }


def _em_canal(ctx: dict) -> bool:
    return is_canal_compartilhado(ctx.get("channel_id", ""), ctx.get("channel_name", ""))


def _opcoes_demanda(channel_id: str) -> list[dict]:
    """option_groups para menus de demanda: grupo = nível 1; opções = ele e seus subtipos."""
    grupos = []
    for d in arvore_demandas(channel_id)[:100]:
        opcoes = [_opcao(f"📂 {d['nome']}", d["id"])]
        opcoes += [_opcao(f"↳ {d['nome']} › {f['nome']}", f["id"]) for f in d["filhos"]]
        grupos.append({"label": _txt(d["nome"]), "options": opcoes[:100]})
    return grupos


def _achar_opcao(grupos: list[dict], valor) -> dict | None:
    for g in grupos:
        for o in g["options"]:
            if o["value"] == str(valor):
                return o
    return None


def _extrair_contexto_view(view: dict) -> dict:
    try:
        meta = json.loads(view.get("private_metadata") or "{}")
    except Exception:
        meta = {}
    return {
        "channel_id": meta.get("channel_id", ""),
        "channel_name": meta.get("channel_name", ""),
        "pilha": meta.get("pilha") or [],
        "tela": meta.get("tela") or {"t": "home"},
    }


# ==============================================================================
# TELA INICIAL (/t)
# ==============================================================================
def montar_view_busca_dinamica(user_id: str, ctx: dict, aviso_topo: str = None) -> dict:
    channel_id = ctx.get("channel_id", "")
    em_canal = _em_canal(ctx)
    blocos = []
    _aviso(blocos, f"✓ {aviso_topo}" if aviso_topo and not aviso_topo.startswith("⚠") else aviso_topo)

    # Mais usados (1 clique)
    top_templates = buscar_top_templates(user_id, channel_id, limite=4)
    if top_templates:
        botoes = [
            {
                "type": "button",
                "text": _txt(f"{ICONES_ESCOPO.get(t['escopo'], '')} {t['slug']}", 24),
                "style": "primary",
                "action_id": f"btn_atalho_rapido_{idx}",
                "value": str(t["id"]),
            }
            for idx, t in enumerate(top_templates)
        ]
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": "*Mais usados*"}]})
        blocos.append({"type": "actions", "block_id": "blk_rapidos", "elements": botoes})

    # Busca (abre ao selecionar)
    escopo_busca = f"👤 seus · 📍 #{ctx.get('channel_name', '')}" if em_canal else "👤 seus"
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": f"*Buscar* ({escopo_busca})"}]})
    elementos_nav = [
        {
            "type": "external_select",
            "action_id": "sel_template_dinamico",
            "placeholder": _txt("🔎 Nome, categoria ou demanda…"),
            "min_query_length": 0,
        }
    ]
    # Navegação por demanda (só canal)
    grupos = _opcoes_demanda(channel_id) if em_canal else []
    if grupos:
        elementos_nav.append(
            {
                "type": "static_select",
                "action_id": "sel_demanda_nav",
                "placeholder": _txt("📂 Tipo de demanda…"),
                "option_groups": grupos,
            }
        )
    blocos.append({"type": "actions", "block_id": "blk_escolha", "elements": elementos_nav})

    # Gerenciar (tudo que não é "usar" fica num único menu)
    opcoes_gerenciar = [_opcao("➕ Novo snippet", "novo_snippet")]
    if em_canal:
        opcoes_gerenciar.append(_opcao("➕ Novo lembrete do canal", "novo_lembrete"))
        opcoes_gerenciar.append(_opcao("📂 Demandas do canal", "demandas"))
    opcoes_gerenciar.append(_opcao("🔣 Listas de opções", "listas"))
    if em_canal:
        opcoes_gerenciar.append(_opcao("⚡ Fluxos automáticos", "fluxos"))
    blocos.append({"type": "divider"})
    blocos.append(
        {
            "type": "section",
            "block_id": "blk_gerenciar",
            "text": {"type": "mrkdwn", "text": "⚙️ *Gerenciar*"},
            "accessory": {"type": "overflow", "action_id": "menu_gerenciar", "options": opcoes_gerenciar},
        }
    )

    return {
        "type": "modal",
        "callback_id": "modal_escolher_template",
        "private_metadata": _meta(ctx, {"t": "home"}),
        "title": _txt("ITSM Assistant", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


# ==============================================================================
# DEMANDA (lembretes + subtipos + snippets)
# ==============================================================================
def montar_view_demanda(demanda_id: int, ctx: dict, aviso: str = None) -> dict:
    demanda = buscar_demanda(demanda_id)
    if not demanda:
        return montar_view_mensagem("Demanda", "Essa demanda não existe mais.", ctx)

    caminho = caminho_demanda(demanda_id)
    itens = itens_da_demanda(demanda_id)
    filhos = arvore_demandas(demanda["channel_id"])
    filhos = next((d["filhos"] for d in filhos if d["id"] == demanda_id), [])

    blocos = []
    _aviso(blocos, aviso)
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": f"📂 *{caminho}*"}]})

    for lem in itens["lembretes"][:30]:
        blocos.append(
            {
                "type": "section",
                "block_id": f"lem_{lem['id']}",
                "text": {"type": "mrkdwn", "text": f"📌 *{lem['slug']}*\n{lem['corpo']}"[:2900]},
                "accessory": _overflow_item(lem["id"]),
            }
        )

    if filhos:
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": "*Subtipos*"}]})
        blocos.append(
            {
                "type": "actions",
                "block_id": "blk_filhos",
                "elements": [
                    {"type": "button", "text": _txt(f"📂 {f['nome']}"), "action_id": f"btn_demanda_{f['id']}",
                     "value": str(f["id"])}
                    for f in filhos[:25]
                ],
            }
        )

    snippets = itens["snippets"][:75]
    if snippets:
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": "*Snippets*"}]})
        for n in range(0, len(snippets), 25):
            blocos.append(
                {
                    "type": "actions",
                    "block_id": f"blk_snip_{n}",
                    "elements": [
                        {"type": "button", "text": _txt(f"📋 {s['slug']}"), "action_id": f"btn_item_{s['id']}",
                         "value": str(s["id"])}
                        for s in snippets[n : n + 25]
                    ],
                }
            )

    if not itens["lembretes"] and not snippets and not filhos:
        blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "_Nada cadastrado aqui ainda._"}})

    blocos.append({"type": "divider"})
    blocos.append(
        {
            "type": "section",
            "block_id": "blk_add_demanda",
            "text": {"type": "mrkdwn", "text": "⚙️ *Adicionar nesta demanda*"},
            "accessory": {
                "type": "overflow",
                "action_id": "menu_add_demanda",
                "options": [
                    _opcao("📋 Novo snippet", json.dumps({"tipo": "snippet", "demanda_id": demanda_id})),
                    _opcao("📌 Novo lembrete", json.dumps({"tipo": "lembrete", "demanda_id": demanda_id})),
                ],
            },
        }
    )

    return {
        "type": "modal",
        "callback_id": "modal_demanda",
        "private_metadata": _meta(ctx, {"t": "demanda", "id": demanda_id}),
        "title": _txt(demanda["nome"], 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_mensagem(titulo: str, texto: str, ctx: dict) -> dict:
    return {
        "type": "modal",
        "callback_id": "modal_mensagem",
        "private_metadata": _meta(ctx, {"t": "mensagem"}),
        "title": _txt(titulo, 24),
        "close": _fechar(ctx),
        "blocks": [{"type": "section", "text": {"type": "mrkdwn", "text": texto[:2900]}}],
    }


# ==============================================================================
# CADASTRO / EDIÇÃO DE SNIPPET OU LEMBRETE
# ==============================================================================
def montar_view_cadastro(ctx: dict, template_editar: dict = None, rascunho: dict = None) -> dict:
    modo_edicao = template_editar is not None
    channel_id = ctx.get("channel_id", "")
    em_canal = _em_canal(ctx)

    dados = {"escopo": "pessoal", "tipo": "snippet", "demanda_id": None, "nova_demanda": "",
             "slug": "", "categoria": "", "corpo": ""}
    if modo_edicao:
        dados.update({k: template_editar.get(k) for k in ("escopo", "tipo", "demanda_id", "slug", "categoria", "corpo")})
    if rascunho:
        dados.update({k: v for k, v in rascunho.items() if v is not None})

    pode_canal = em_canal or (modo_edicao and template_editar["escopo"] == "canal")
    if dados["escopo"] == "canal" and not pode_canal:
        dados["escopo"] = "pessoal"
    eh_canal = dados["escopo"] == "canal"
    eh_lembrete = eh_canal and dados["tipo"] == "lembrete"
    canal_alvo = (template_editar or {}).get("channel_id") or channel_id

    opcoes_escopo = [_opcao("👤 Pessoal (só eu vejo)", "pessoal")]
    if pode_canal:
        nome_canal = ctx.get("channel_name") if em_canal else "canal do item"
        opcoes_escopo.append(_opcao(f"📍 Do canal (#{nome_canal})", "canal"))

    blocos = [
        {
            "type": "input",
            "block_id": "blk_escopo",
            "dispatch_action": True,
            "label": _txt("Visibilidade"),
            "element": {
                "type": "static_select",
                "action_id": "sel_escopo",
                "options": opcoes_escopo,
                "initial_option": next(o for o in opcoes_escopo if o["value"] == dados["escopo"]),
            },
        }
    ]

    if eh_canal:
        opcoes_tipo = [
            _opcao("📋 Snippet: mensagem para copiar", "snippet"),
            _opcao("📌 Lembrete: nota do processo", "lembrete"),
        ]
        blocos.append(
            {
                "type": "input",
                "block_id": "blk_tipo",
                "dispatch_action": True,
                "label": _txt("Tipo"),
                "element": {
                    "type": "radio_buttons",
                    "action_id": "rad_tipo",
                    "options": opcoes_tipo,
                    "initial_option": opcoes_tipo[1] if eh_lembrete else opcoes_tipo[0],
                },
            }
        )
        grupos = _opcoes_demanda(canal_alvo)
        if grupos:
            el = {"type": "static_select", "action_id": "sel_demanda", "placeholder": _txt("Escolha…"),
                  "option_groups": grupos}
            inicial = _achar_opcao(grupos, dados["demanda_id"]) if dados["demanda_id"] else None
            if inicial:
                el["initial_option"] = inicial
            blocos.append(
                {
                    "type": "input",
                    "block_id": "blk_demanda",
                    "optional": True,
                    "label": _txt("Demanda" + ("" if eh_lembrete else " (opcional)")),
                    "element": el,
                }
            )
        el_nova = {"type": "plain_text_input", "action_id": "inp_nova_demanda",
                   "placeholder": _txt("Ex: Aprovações > GCT")}
        if dados["nova_demanda"]:
            el_nova["initial_value"] = dados["nova_demanda"]
        blocos.append(
            {
                "type": "input",
                "block_id": "blk_nova_demanda",
                "optional": True,
                "label": _txt("Ou crie uma demanda nova" if grupos else "Demanda" + ("" if eh_lembrete else " (opcional)")),
                "hint": _txt("Use > para subtipo. Ex: Aprovações > Banco de dados", 150),
                "element": el_nova,
            }
        )
    else:
        el_cat = {"type": "plain_text_input", "action_id": "inp_categoria",
                  "placeholder": _txt("Ex: Validação, Mudanças, Incidentes")}
        if dados["categoria"]:
            el_cat["initial_value"] = dados["categoria"]
        blocos.append({"type": "input", "block_id": "blk_categoria", "optional": True,
                       "label": _txt("Categoria (opcional, ajuda na busca)"), "element": el_cat})

    el_slug = {"type": "plain_text_input", "action_id": "inp_slug",
               "placeholder": _txt("Ex: Aprovação GCT" if eh_lembrete else "Ex: Validar Card")}
    if dados["slug"]:
        el_slug["initial_value"] = dados["slug"]
    blocos.append({"type": "input", "block_id": "blk_slug", "label": _txt("Nome"), "element": el_slug})

    el_corpo = {
        "type": "plain_text_input",
        "action_id": "inp_corpo",
        "multiline": True,
        "placeholder": _txt(
            "1. Peça ao gestor aprovar no card\n2. Depois mova para 'Aprovado'"
            if eh_lembrete
            else "{{saudacao}}! Pode validar o card {{link_jira}} por gentileza?",
            150,
        ),
    }
    if dados["corpo"]:
        el_corpo["initial_value"] = dados["corpo"]
    blocos.append({"type": "input", "block_id": "blk_corpo",
                   "label": _txt("Lembrete (o que fazer)" if eh_lembrete else "Mensagem"), "element": el_corpo})

    if not eh_lembrete:
        listas = obter_todas_listas_opcoes()
        tags_listas = ", ".join(f"`{{{{{k}}}}}`" for k in listas) if listas else "_nenhuma_"
        blocos.append(
            {
                "type": "context",
                "elements": [
                    {
                        "type": "mrkdwn",
                        "text": "*Parâmetros:* `{{saudacao}}` · `{{data}}` · `{{link_jira}}` · `{{link_...}}`\n"
                        f"*Listas:* {tags_listas} · *Livre:* `{{{{qualquer_nome}}}}`",
                    }
                ],
            }
        )

    titulo = ("Editar " if modo_edicao else "Novo ") + ("lembrete" if eh_lembrete else "snippet")
    return {
        "type": "modal",
        "callback_id": "modal_salvar_template",
        "private_metadata": _meta(
            ctx,
            {"t": "cadastro"},
            template_id_edicao=template_editar["id"] if modo_edicao else None,
            channel_id_original=template_editar.get("channel_id") if modo_edicao else None,
        ),
        "title": _txt(titulo, 24),
        "submit": _txt("Salvar", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def ler_rascunho_cadastro(estado: dict) -> dict:
    """Lê os campos do modal de cadastro (para redesenhar sem perder o que foi digitado)."""

    def val(bloco, acao, tipo="value"):
        campo = estado.get(bloco, {}).get(acao, {})
        if tipo == "option":
            opt = campo.get("selected_option")
            return opt["value"] if opt else None
        return campo.get("value")

    demanda = val("blk_demanda", "sel_demanda", "option")
    return {
        "escopo": val("blk_escopo", "sel_escopo", "option") or "pessoal",
        "tipo": val("blk_tipo", "rad_tipo", "option") or "snippet",
        "demanda_id": int(demanda) if demanda else None,
        "nova_demanda": val("blk_nova_demanda", "inp_nova_demanda") or "",
        "slug": val("blk_slug", "inp_slug") or "",
        "categoria": val("blk_categoria", "inp_categoria") or "",
        "corpo": val("blk_corpo", "inp_corpo") or "",
    }


# ==============================================================================
# LISTAS DE OPÇÕES
# ==============================================================================
def montar_view_cadastro_opcoes(ctx: dict, aviso: str = None) -> dict:
    listas = obter_todas_listas_opcoes()
    resumo = "\n".join(f"• `{{{{{k}}}}}`: {', '.join(v)}" for k, v in listas.items()) or "_Nenhuma cadastrada._"
    blocos = []
    _aviso(blocos, aviso)
    blocos += [
        {
            "type": "input",
            "block_id": "blk_nome_lista",
            "label": _txt("Nome do parâmetro (sem chaves)"),
            "hint": _txt("Ex: ambiente (para usar {{ambiente}} no texto). Mesmo nome = substitui."),
            "element": {"type": "plain_text_input", "action_id": "inp_nome_lista", "placeholder": _txt("ambiente")},
        },
        {
            "type": "input",
            "block_id": "blk_itens_lista",
            "label": _txt("Opções separadas por vírgula"),
            "element": {"type": "plain_text_input", "action_id": "inp_itens_lista",
                        "placeholder": _txt("Homologação, Produção, Sandbox")},
        },
        {"type": "divider"},
        {"type": "context", "elements": [{"type": "mrkdwn", "text": ("*Listas existentes:*\n" + resumo)[:2900]}]},
    ]
    return {
        "type": "modal",
        "callback_id": "modal_salvar_lista_opcoes",
        "private_metadata": _meta(ctx, {"t": "listas"}),
        "title": _txt("Listas de opções", 24),
        "submit": _txt("Salvar", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


# ==============================================================================
# PREENCHIMENTO E RESULTADO
# ==============================================================================
def montar_view_preenchimento(template: dict, ctx: dict, valores_iniciais: dict = None) -> dict:
    valores_iniciais = valores_iniciais or {}
    vars_manuais = [v for v in extrair_variaveis(template["corpo"]) if v not in VARIAVEIS_AUTOMATICAS]
    listas_selecao = obter_todas_listas_opcoes()
    icone = ICONES_ESCOPO.get(template["escopo"], "")
    subtitulo = caminho_demanda(template.get("demanda_id")) or template["categoria"]

    blocos = [
        {
            "type": "section",
            "block_id": "blk_cabecalho",
            "text": {"type": "mrkdwn", "text": f"{icone} *{template['slug']}*\n_{subtitulo}_"},
            "accessory": _overflow_item(template["id"]),
        },
        {"type": "divider"},
    ]

    for var in vars_manuais:
        valor_atual = valores_iniciais.get(var, "")
        label_bonita = var.replace("_", " ").capitalize()

        if var in listas_selecao and listas_selecao[var]:
            opcoes = [_opcao(item, item) for item in listas_selecao[var][:100]]
            elemento = {"type": "static_select", "action_id": f"inp_{var}", "options": opcoes}
            inicial = next((o for o in opcoes if o["value"] == valor_atual), None)
            if inicial:
                elemento["initial_option"] = inicial
        else:
            elemento = {"type": "plain_text_input", "action_id": f"inp_{var}"}
            if valor_atual:
                elemento["initial_value"] = valor_atual
            if "jira" in var.lower():
                elemento["placeholder"] = _txt("Ex: WB-15")

        blocos.append({"type": "input", "block_id": f"blk_{var}", "label": _txt(label_bonita), "element": elemento})

    return {
        "type": "modal",
        "callback_id": "modal_preencher_template",
        "private_metadata": _meta(ctx, {"t": "preencher", "id": template["id"]}, template_id=template["id"]),
        "title": _txt(template["slug"], 24),
        "submit": _txt("Gerar mensagem", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_resultado_copia(template: dict, ctx: dict, texto_final: str, valores_brutos: dict) -> dict:
    incrementar_uso(template["id"])
    blocos = [
        {"type": "section", "text": {"type": "mrkdwn", "text": f"```\n{texto_final}\n```"[:2900]}},
        {
            "type": "context",
            "elements": [
                {"type": "mrkdwn", "text": "Clique no ícone de *copiar* da caixa e cole (`Ctrl+V`) no chat."}
            ],
        },
    ]
    if valores_brutos:
        blocos.append(
            {
                "type": "actions",
                "block_id": "blk_resultado",
                "elements": [
                    {"type": "button", "text": _txt("✏️ Alterar valores"), "action_id": "btn_editar_no_modal",
                     "value": str(template["id"])}
                ],
            }
        )
    return {
        "type": "modal",
        "callback_id": "modal_resultado_pronto",
        "private_metadata": _meta(ctx, {"t": "resultado"}, template_id=template["id"], valores=valores_brutos),
        "title": _txt("Mensagem pronta", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


# ==============================================================================
# DEMANDAS DO CANAL (gestão)
# ==============================================================================
def montar_view_demandas_admin(ctx: dict, aviso: str = None) -> dict:
    channel_id = ctx.get("channel_id", "")
    contagem = contar_itens_por_demanda(channel_id)
    blocos = []
    _aviso(blocos, aviso)
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                   "Organize os snippets e lembretes deste canal por tipo de demanda (até 2 níveis). "
                   "Snippets pessoais não usam demandas."}]})

    def linha(d, prefixo):
        n = contagem.get(d["id"], 0)
        return {
            "type": "section",
            "block_id": f"dem_{d['id']}",
            "text": {"type": "mrkdwn", "text": f"{prefixo}*{d['nome']}*  ·  _{n} {'item' if n == 1 else 'itens'}_"},
            "accessory": {
                "type": "overflow",
                "action_id": "menu_demanda",
                "options": [_opcao("🗑️ Excluir", json.dumps({"acao": "excluir", "id": d["id"]}))],
            },
        }

    arvore = arvore_demandas(channel_id)
    for d in arvore:
        if len(blocos) > 85:
            break
        blocos.append(linha(d, "📂 "))
        for f in d["filhos"]:
            blocos.append(linha(f, "        ↳ "))
    if not arvore:
        blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "_Nenhuma demanda ainda._"}})

    blocos.append({"type": "divider"})
    blocos.append(
        {
            "type": "input",
            "block_id": "blk_nova_demanda",
            "label": _txt("Nova demanda"),
            "hint": _txt("Use > para criar um subtipo. Ex: Aprovações > GCT"),
            "element": {"type": "plain_text_input", "action_id": "inp_nova_demanda",
                        "placeholder": _txt("Aprovações > Banco de dados")},
        }
    )
    return {
        "type": "modal",
        "callback_id": "modal_demandas",
        "private_metadata": _meta(ctx, {"t": "demandas"}),
        "title": _txt("Demandas do canal", 24),
        "submit": _txt("Adicionar", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


# ==============================================================================
# FLUXOS AUTOMÁTICOS (/t fluxos)
# ==============================================================================
def montar_view_fluxos(ctx: dict, aviso: str = None) -> dict:
    blocos = []
    _aviso(blocos, aviso)
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                   "O bot lê as mensagens novas deste canal. Se uma citar o projeto Jira e/ou as palavras de um "
                   "fluxo, ele *responde na thread* ou *te sugere a resposta no privado*. "
                   "O bot precisa ter sido adicionado ao canal."}]})

    if not _em_canal(ctx):
        blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "Abra `/t fluxos` dentro de um canal."}})
    else:
        fluxos = listar_fluxos(ctx.get("channel_id", ""))
        for f in fluxos[:40]:
            tpl = buscar_template_por_id(f["template_id"])
            status = "✅ ativo" if f["ativo"] else "⏸️ pausado"
            modo = "💬 responde na thread" if f["modo"] == "responder" else "👁 sugere no privado"
            regras = []
            if f["projetos"]:
                regras.append("Projetos: " + ", ".join(f"`{p}`" for p in f["projetos"]))
            if f["palavras"]:
                regras.append("Palavras: " + ", ".join(f"`{p}`" for p in f["palavras"]))
            resposta = f"📋 {tpl['slug']}" if tpl else "⚠️ snippet excluído"
            blocos.append(
                {
                    "type": "section",
                    "block_id": f"flx_{f['id']}",
                    "text": {"type": "mrkdwn", "text": (
                        f"⚡ *{f['nome']}*  ·  {status}  ·  {modo}\n"
                        f"{' · '.join(regras)}\nResposta: {resposta}  ·  _{f['usos']} usos_"
                    )[:2900]},
                    "accessory": {
                        "type": "overflow",
                        "action_id": "menu_fluxo",
                        "options": [
                            _opcao("✏️ Editar", json.dumps({"acao": "editar", "id": f["id"]})),
                            _opcao("⏸️ Pausar" if f["ativo"] else "▶️ Ativar", json.dumps({"acao": "alternar", "id": f["id"]})),
                            _opcao("🗑️ Excluir", json.dumps({"acao": "excluir", "id": f["id"]})),
                        ],
                    },
                }
            )
        if not fluxos:
            blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "_Nenhum fluxo neste canal ainda._"}})
        blocos.append(
            {
                "type": "actions",
                "block_id": "blk_fluxos",
                "elements": [{"type": "button", "text": _txt("➕ Novo fluxo"), "style": "primary",
                              "action_id": "btn_novo_fluxo", "value": "novo"}],
            }
        )

    return {
        "type": "modal",
        "callback_id": "modal_fluxos",
        "private_metadata": _meta(ctx, {"t": "fluxos"}),
        "title": _txt("Fluxos automáticos", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_cadastro_fluxo(ctx: dict, fluxo: dict = None) -> dict:
    snippets = listar_snippets_canal(ctx.get("channel_id", ""))
    if not snippets:
        return montar_view_mensagem(
            "Novo fluxo",
            "Este canal ainda não tem *snippets de canal*. Crie um em ⚙️ Gerenciar → Novo snippet "
            "(visibilidade *Do canal*) e depois volte aqui.",
            ctx,
        )
    fluxo = fluxo or {}
    opcoes_snip = []
    for s in snippets[:100]:
        caminho = caminho_demanda(s["demanda_id"])
        opcoes_snip.append(_opcao(f"📋 {s['slug']}" + (f"  ({caminho})" if caminho else ""), s["id"]))
    el_snip = {"type": "static_select", "action_id": "sel_snippet", "options": opcoes_snip,
               "placeholder": _txt("Qual snippet o bot deve usar?")}
    inicial = next((o for o in opcoes_snip if o["value"] == str(fluxo.get("template_id"))), None)
    if inicial:
        el_snip["initial_option"] = inicial

    opcoes_modo = [
        _opcao("👁 Sugerir: me manda no privado para eu revisar", "sugerir"),
        _opcao("💬 Responder direto na thread da mensagem", "responder"),
    ]

    def entrada(bloco, acao, rotulo, valor, placeholder, opcional=False, hint=None):
        el = {"type": "plain_text_input", "action_id": acao, "placeholder": _txt(placeholder)}
        if valor:
            el["initial_value"] = valor
        b = {"type": "input", "block_id": bloco, "label": _txt(rotulo), "element": el, "optional": opcional}
        if hint:
            b["hint"] = _txt(hint, 150)
        return b

    blocos = [
        entrada("blk_nome", "inp_nome", "Nome do fluxo", fluxo.get("nome"), "Ex: Aprovação GMUD"),
        entrada("blk_projetos", "inp_projetos", "Projetos do Jira (opcional)", ", ".join(fluxo.get("projetos", [])),
                "GMUD, GBD", True, "Chave (GMUD-123) ou nome do projeto citado na mensagem. Separe por vírgula."),
        entrada("blk_palavras", "inp_palavras", "Palavras-chave (opcional)", ", ".join(fluxo.get("palavras", [])),
                "aprovação, aprovador", True, "Basta uma aparecer. Acentos e maiúsculas são ignorados."),
        {"type": "input", "block_id": "blk_snippet", "label": _txt("Resposta"), "element": el_snip},
        {
            "type": "input",
            "block_id": "blk_modo",
            "label": _txt("Quando reconhecer"),
            "element": {
                "type": "radio_buttons",
                "action_id": "rad_modo",
                "options": opcoes_modo,
                "initial_option": opcoes_modo[1] if fluxo.get("modo") == "responder" else opcoes_modo[0],
            },
        },
        {"type": "context", "elements": [{"type": "mrkdwn", "text":
         "Preencha projetos, palavras ou os dois. `{{link_jira}}` e `{{projeto}}` do snippet são preenchidos com "
         "o card/projeto citado; se faltar algum campo, o bot só sugere no privado."}]},
    ]
    return {
        "type": "modal",
        "callback_id": "modal_salvar_fluxo",
        "private_metadata": _meta(ctx, {"t": "cadastro_fluxo"}, fluxo_id=fluxo.get("id")),
        "title": _txt("Editar fluxo" if fluxo.get("id") else "Novo fluxo", 24),
        "submit": _txt("Salvar", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_tela(descritor: dict, user_id: str, ctx: dict, aviso: str = None) -> dict:
    """Reconstrói uma tela a partir do descritor salvo em `pilha`/`tela`."""
    t = (descritor or {}).get("t", "home")
    if t == "demanda" and descritor.get("id"):
        return montar_view_demanda(int(descritor["id"]), ctx, aviso=aviso)
    if t == "preencher" and descritor.get("id"):
        template = buscar_template_por_id(int(descritor["id"]))
        if template and any(v not in VARIAVEIS_AUTOMATICAS for v in extrair_variaveis(template["corpo"])):
            return montar_view_preenchimento(template, ctx)
    if t == "fluxos":
        return montar_view_fluxos(ctx, aviso=aviso)
    if t == "demandas":
        return montar_view_demandas_admin(ctx, aviso=aviso)
    if t == "listas":
        return montar_view_cadastro_opcoes(ctx, aviso=aviso)
    return montar_view_busca_dinamica(user_id, ctx, aviso_topo=aviso)
