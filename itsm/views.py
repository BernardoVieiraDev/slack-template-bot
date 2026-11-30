"""Builders de modais (Block Kit). Funções puras que retornam payloads para views.open/push/update.

Navegação: cada tela guarda em private_metadata o contexto (canal), a sua própria descrição
(`tela`) e a `pilha` de descrições das telas abaixo dela (modais empilhados, máx. 3 no Slack).
Por isso as telas não têm botões "Voltar": o fechar de um modal empilhado já volta.
`app` indica qual comando abriu a tela: 'snippets' (/t), 'notas' ou 'fluxos'.

Padrão visual: sem menus "..." (overflow) e sem emojis decorativos. Ações são botões com texto.
"""
import json
import threading

from .config import COMANDO_FLUXOS, COMANDO_NOTAS
from .db import (
    arvore_demandas,
    buscar_demanda,
    buscar_top_templates,
    buscar_template_por_id,
    caminho_demanda,
    contar_itens_por_demanda,
    demandas_com_itens,
    incrementar_uso,
    itens_da_demanda,
    listar_fluxos,
    listar_snippets_canal,
    obter_todas_listas_opcoes,
)
from .motor import VARIAVEIS_AUTOMATICAS, extrair_variaveis, is_canal_compartilhado

MAX_PILHA = 3  # limite do Slack para views empilhadas


# ==============================================================================
# HELPERS
# ==============================================================================
def _txt(texto: str, limite: int = 75) -> dict:
    return {"type": "plain_text", "text": (texto or " ")[:limite]}


def _opcao(texto: str, valor) -> dict:
    return {"text": _txt(texto), "value": str(valor)[:150]}


def _botao(texto: str, action_id: str, valor="x", estilo: str = None, confirmar: str = None) -> dict:
    b = {"type": "button", "text": _txt(texto), "action_id": action_id, "value": str(valor)}
    if estilo:
        b["style"] = estilo
    if confirmar:
        b["confirm"] = {
            "title": _txt("Confirmar", 100),
            "text": {"type": "mrkdwn", "text": confirmar},
            "confirm": _txt("Excluir", 30),
            "deny": _txt("Cancelar", 30),
            "style": "danger",
        }
    return b


def _titulo(texto: str) -> dict:
    return {"type": "context", "elements": [{"type": "mrkdwn", "text": f"*{texto}*"}]}


def _meta(ctx: dict, tela: dict, **extra) -> str:
    dados = {
        "app": ctx.get("app", "snippets"),
        "channel_id": ctx.get("channel_id", ""),
        "channel_name": ctx.get("channel_name", ""),
        "pilha": ctx.get("pilha") or [],
        "tela": tela,
        **({"substituiu": ctx["substituiu"]} if ctx.get("substituiu") else {}),
        **({"msg": ctx["msg"]} if ctx.get("msg") else {}),
        **extra,
    }
    return json.dumps(dados, ensure_ascii=False)


def _fechar(ctx: dict) -> dict:
    return _txt("Voltar" if ctx.get("pilha") else "Fechar", 24)


def _aviso(blocos: list, aviso: str = None):
    if aviso:
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": aviso}]})


def _em_canal(ctx: dict) -> bool:
    return is_canal_compartilhado(ctx.get("channel_id", ""), ctx.get("channel_name", ""))


def _opcoes_demanda(channel_id: str, somente: set = None) -> list[dict]:
    """option_groups das demandas do canal: grupo = nível 1; opções = ele e seus subtipos.
    `somente`: se informado, mostra só essas demandas (ex: as que têm snippets)."""
    grupos = []
    for d in arvore_demandas(channel_id)[:100]:
        if somente is not None and d["id"] not in somente:
            continue
        opcoes = [_opcao(d["nome"], d["id"])]
        opcoes += [_opcao(f"{d['nome']} › {f['nome']}", f["id"]) for f in d["filhos"]
                   if somente is None or f["id"] in somente]
        grupos.append({"label": _txt(d["nome"]), "options": opcoes[:100]})
    return grupos


def _achar_opcao(grupos: list[dict], valor) -> dict | None:
    for g in grupos:
        for o in g["options"]:
            if o["value"] == str(valor):
                return o
    return None


def _botoes_em_blocos(prefixo_bloco: str, botoes: list[dict]) -> list[dict]:
    return [
        {"type": "actions", "block_id": f"{prefixo_bloco}_{n}", "elements": botoes[n : n + 25]}
        for n in range(0, len(botoes), 25)
    ]


def _campo_busca(action_id: str, rotulo: str, placeholder: str) -> list[dict]:
    """Busca no topo da tela, no tamanho padrão do Slack. Abre o item assim que é escolhido.
    Não usar bloco `input` aqui: fica largo demais e o Slack mostra "Are you sure you want to leave?"
    ao fechar telas com input alterado (decisão do dono do projeto: barra pequena)."""
    return [
        _titulo(rotulo),
        {
            "type": "actions",
            "block_id": "blk_busca",
            "elements": [{
                "type": "external_select",
                "action_id": action_id,
                "placeholder": _txt(placeholder),
                "min_query_length": 0,
            }],
        },
    ]


def _menu_demandas(grupos: list[dict]) -> list[dict]:
    if not grupos:
        return []
    return [
        _titulo("Ou navegue por tipo de demanda"),
        {
            "type": "actions",
            "block_id": "blk_escolha",
            "elements": [{"type": "static_select", "action_id": "sel_demanda_nav",
                          "placeholder": _txt("Tipo de demanda"), "option_groups": grupos}],
        },
    ]


def _extrair_contexto_view(view: dict) -> dict:
    try:
        meta = json.loads(view.get("private_metadata") or "{}")
    except Exception:
        meta = {}
    return {
        "app": meta.get("app", "snippets"),
        "channel_id": meta.get("channel_id", ""),
        "channel_name": meta.get("channel_name", ""),
        "pilha": meta.get("pilha") or [],
        "tela": meta.get("tela") or {"t": "home"},
        "substituiu": meta.get("substituiu"),
        "msg": meta.get("msg"),
    }


# ==============================================================================
# TELAS INICIAIS (/t = snippets, comando de notas)
# ==============================================================================
def montar_view_busca_dinamica(user_id: str, ctx: dict, aviso_topo: str = None) -> dict:
    """Tela inicial do /t (só snippets)."""
    channel_id = ctx.get("channel_id", "")
    em_canal = _em_canal(ctx)
    blocos = []
    _aviso(blocos, aviso_topo)
    msg = ctx.get("msg") or {}
    if msg:
        cards = f" · card citado: *{', '.join(msg['chaves'])}*" if msg.get("chaves") else ""
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                       f"Respondendo a <@{msg.get('autor', '')}>{cards}. Copie a mensagem pronta e cole na thread."}]})
    blocos += _campo_busca("sel_template_dinamico", "Buscar snippet", "Digite o nome, categoria ou demanda")

    top_templates = buscar_top_templates(user_id, channel_id, limite=4)
    if top_templates:
        blocos.append(_titulo("Mais usados"))
        blocos.append(
            {
                "type": "actions",
                "block_id": "blk_rapidos",
                "elements": [
                    _botao(t["slug"][:24], f"btn_atalho_rapido_{idx}", t["id"], "primary")
                    for idx, t in enumerate(top_templates)
                ],
            }
        )

    if em_canal:
        blocos += _menu_demandas(_opcoes_demanda(channel_id, demandas_com_itens(channel_id, "snippet")))

    blocos.append({"type": "divider"})
    blocos.append({"type": "actions", "block_id": "blk_gerenciar", "elements": [_botao("Gerenciar", "btn_gerenciar")]})

    return {
        "type": "modal",
        "callback_id": "modal_escolher_template",
        "private_metadata": _meta(ctx, {"t": "home"}),
        "title": _txt("Snippets", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_notas(ctx: dict, aviso: str = None) -> dict:
    """Tela inicial do comando de notas (só do canal)."""
    channel_id = ctx.get("channel_id", "")
    blocos = []
    _aviso(blocos, aviso)
    if not _em_canal(ctx):
        blocos.append({"type": "section", "text": {"type": "mrkdwn", "text":
                       f"As notas são do canal. Use `{COMANDO_NOTAS}` dentro de um canal."}})
    else:
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                       f"Notas de processo de *#{ctx.get('channel_name', '')}*: o que fazer em cada tipo de demanda."}]})
        grupos = _opcoes_demanda(channel_id, demandas_com_itens(channel_id, "lembrete"))
        if grupos:
            blocos += _campo_busca("sel_nota_busca", "Buscar nota", "Digite o nome ou a demanda")
            blocos += _menu_demandas(grupos)
        else:
            blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "_Nenhuma nota neste canal ainda._"}})
        blocos.append({"type": "divider"})
        blocos.append(
            {
                "type": "actions",
                "block_id": "blk_notas",
                "elements": [
                    _botao("Nova nota", "btn_nova_nota", "nova"),
                    _botao("Demandas do canal", "btn_abrir_demandas", "demandas"),
                ],
            }
        )
    return {
        "type": "modal",
        "callback_id": "modal_notas",
        "private_metadata": _meta({**ctx, "app": "notas"}, {"t": "home"}),
        "title": _txt("Notas", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_gerenciar(ctx: dict, aviso: str = None) -> dict:
    em_canal = _em_canal(ctx)
    itens = [("novo_snippet", "Novo snippet", "Mensagem com campos para preencher e copiar.", "Criar")]
    if em_canal:
        itens.append(("demandas", "Demandas do canal", "Tipos e subtipos que organizam este canal.", "Abrir"))
    itens.append(("listas", "Listas de opções", "Menus suspensos usados nos campos dos snippets.", "Abrir"))

    blocos = []
    _aviso(blocos, aviso)
    for chave, nome, desc, rotulo in itens:
        blocos.append(
            {
                "type": "section",
                "block_id": f"ger_{chave}",
                "text": {"type": "mrkdwn", "text": f"*{nome}*\n{desc}"},
                "accessory": _botao(rotulo, f"btn_ger_{chave}", chave),
            }
        )
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                   f"Notas de processo: `{COMANDO_NOTAS}` · Respostas automáticas: `{COMANDO_FLUXOS}`"}]})
    return {
        "type": "modal",
        "callback_id": "modal_gerenciar",
        "private_metadata": _meta(ctx, {"t": "gerenciar"}),
        "title": _txt("Gerenciar", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


# ==============================================================================
# DEMANDA (vista de snippets ou de notas) E TELA DA NOTA
# ==============================================================================
def montar_view_demanda(demanda_id: int, ctx: dict, aviso: str = None) -> dict:
    """Demanda vista pelo /t (snippets) ou pelo comando de notas (notas), conforme ctx['app']."""
    demanda = buscar_demanda(demanda_id)
    if not demanda:
        return montar_view_mensagem("Demanda", "Essa demanda não existe mais.", ctx)

    notas = ctx.get("app") == "notas"
    tipo = "lembrete" if notas else "snippet"
    com_itens = demandas_com_itens(demanda["channel_id"], tipo)
    itens = itens_da_demanda(demanda_id)["lembretes" if notas else "snippets"]
    filhos = next((d["filhos"] for d in arvore_demandas(demanda["channel_id"]) if d["id"] == demanda_id), [])
    filhos = [f for f in filhos if f["id"] in com_itens]

    blocos = []
    _aviso(blocos, aviso)
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": caminho_demanda(demanda_id)}]})

    if filhos:
        blocos.append(_titulo("Subtipos"))
        blocos += _botoes_em_blocos("blk_filhos", [_botao(f["nome"], f"btn_demanda_{f['id']}", f["id"]) for f in filhos[:50]])
    if itens:
        blocos.append(_titulo("Notas" if notas else "Snippets"))
        # Itens (snippets/notas) em verde; botões de criar ficam cinza, separados por divisor
        blocos += _botoes_em_blocos("blk_itens", [_botao(x["slug"], f"btn_item_{x['id']}", x["id"], "primary") for x in itens[:75]])
    if not itens and not filhos:
        blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "_Nada cadastrado aqui ainda._"}})

    blocos.append({"type": "divider"})
    blocos.append({"type": "actions", "block_id": "blk_add_demanda", "elements": [
        _botao("Nova nota aqui" if notas else "Novo snippet aqui", f"btn_add_{tipo}", demanda_id)]})
    return {
        "type": "modal",
        "callback_id": "modal_demanda",
        "private_metadata": _meta(ctx, {"t": "demanda", "id": demanda_id}),
        "title": _txt(demanda["nome"], 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_lembrete(template_id: int, ctx: dict, aviso: str = None) -> dict:
    """Tela própria de uma nota."""
    lem = buscar_template_por_id(template_id)
    if not lem:
        return montar_view_mensagem("Nota", "Essa nota não existe mais.", ctx)
    blocos = []
    _aviso(blocos, aviso)
    caminho = caminho_demanda(lem.get("demanda_id"))
    if caminho:
        blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text": f"Nota · {caminho}"}]})
    blocos += [
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*{lem['slug']}*"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": lem["corpo"][:2900] or " "}},
        {"type": "divider"},
        {"type": "actions", "block_id": "blk_lembrete", "elements": [_botao("Editar", "btn_editar_item", lem["id"])]},
    ]
    return {
        "type": "modal",
        "callback_id": "modal_lembrete",
        "private_metadata": _meta({**ctx, "app": "notas"}, {"t": "lembrete", "id": lem["id"]}),
        "title": _txt(lem["slug"], 24),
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
# CADASTRO / EDIÇÃO DE SNIPPET OU NOTA (tipo 'lembrete' no banco)
# ==============================================================================
def montar_view_cadastro(ctx: dict, template_editar: dict = None, rascunho: dict = None) -> dict:
    """Formulário de snippet (escopo pessoal/canal) ou de nota (sempre do canal, com demanda obrigatória)."""
    modo_edicao = template_editar is not None
    channel_id = ctx.get("channel_id", "")
    em_canal = _em_canal(ctx)

    dados = {"escopo": "pessoal", "tipo": "snippet", "demanda_id": None, "slug": "", "categoria": "", "corpo": ""}
    if modo_edicao:
        dados.update({k: template_editar.get(k) for k in dados})
    if rascunho:
        dados.update({k: v for k, v in rascunho.items() if k in dados and v is not None})

    eh_nota = dados["tipo"] == "lembrete"
    if eh_nota:
        dados["escopo"] = "canal"
        if not em_canal and not modo_edicao:
            return montar_view_mensagem("Nova nota", f"As notas são do canal. Use `{COMANDO_NOTAS}` dentro de um canal.", ctx)

    pode_canal = em_canal or (modo_edicao and template_editar["escopo"] == "canal")
    if dados["escopo"] == "canal" and not pode_canal:
        dados["escopo"] = "pessoal"
    eh_canal = dados["escopo"] == "canal"
    canal_alvo = (template_editar or {}).get("channel_id") or channel_id

    blocos = []
    if not eh_nota:
        opcoes_escopo = [_opcao("Pessoal (só eu vejo)", "pessoal")]
        if pode_canal:
            nome_canal = ctx.get("channel_name") if em_canal else "canal do item"
            opcoes_escopo.append(_opcao(f"Do canal #{nome_canal}", "canal"))
        blocos.append(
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
        )

    if eh_canal:
        grupos = _opcoes_demanda(canal_alvo)
        if grupos:
            el = {"type": "static_select", "action_id": "sel_demanda", "placeholder": _txt("Escolha"),
                  "option_groups": grupos}
            inicial = _achar_opcao(grupos, dados["demanda_id"]) if dados["demanda_id"] else None
            if inicial:
                el["initial_option"] = inicial
            blocos.append(
                {
                    "type": "input",
                    "block_id": "blk_demanda",
                    "optional": not eh_nota,
                    "label": _txt("Demanda" if eh_nota else "Demanda (opcional)"),
                    "element": el,
                }
            )
        else:
            blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                           "Este canal ainda não tem demandas. Crie em *Demandas do canal*."}]})
    else:
        el_cat = {"type": "plain_text_input", "action_id": "inp_categoria",
                  "placeholder": _txt("Ex: Validação, Mudanças, Incidentes")}
        if dados["categoria"]:
            el_cat["initial_value"] = dados["categoria"]
        blocos.append({"type": "input", "block_id": "blk_categoria", "optional": True,
                       "label": _txt("Categoria (opcional, ajuda na busca)"), "element": el_cat})

    el_slug = {"type": "plain_text_input", "action_id": "inp_slug",
               "placeholder": _txt("Ex: Aprovação GCT" if eh_nota else "Ex: Validar Card")}
    if dados["slug"]:
        el_slug["initial_value"] = dados["slug"]
    blocos.append({"type": "input", "block_id": "blk_slug", "label": _txt("Nome"), "element": el_slug})

    el_corpo = {
        "type": "plain_text_input",
        "action_id": "inp_corpo",
        "multiline": True,
        "placeholder": _txt(
            "1. Peça ao gestor aprovar no card\n2. Depois mova para 'Aprovado'"
            if eh_nota
            else "{{saudacao}}! Pode validar o card {{link_jira}} por gentileza?",
            150,
        ),
    }
    if dados["corpo"]:
        el_corpo["initial_value"] = dados["corpo"]
    blocos.append({"type": "input", "block_id": "blk_corpo",
                   "label": _txt("Nota (o que fazer)" if eh_nota else "Mensagem"), "element": el_corpo})

    if not eh_nota:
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

    if modo_edicao:
        blocos.append({"type": "divider"})
        blocos.append(
            {
                "type": "actions",
                "block_id": "blk_excluir",
                "elements": [_botao("Excluir", "btn_excluir_item", template_editar["id"], "danger",
                                    f"Excluir *{template_editar['slug']}*? Não dá para desfazer.")],
            }
        )

    titulo = ("Editar " if modo_edicao else "Nova " if eh_nota else "Novo ") + ("nota" if eh_nota else "snippet")
    return {
        "type": "modal",
        "callback_id": "modal_salvar_template",
        "private_metadata": _meta(
            {**ctx, "app": "notas" if eh_nota else ctx.get("app", "snippets")},
            {"t": "cadastro"},
            tipo=dados["tipo"],
            template_id_edicao=template_editar["id"] if modo_edicao else None,
            channel_id_original=template_editar.get("channel_id") if modo_edicao else None,
        ),
        "title": _txt(titulo, 24),
        "submit": _txt("Salvar", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def ler_rascunho_cadastro(estado: dict, tipo: str = "snippet") -> dict:
    """Lê os campos do modal de cadastro (para redesenhar sem perder o que foi digitado)."""

    def val(bloco, acao, modo="value"):
        campo = estado.get(bloco, {}).get(acao, {})
        if modo == "option":
            opt = campo.get("selected_option")
            return opt["value"] if opt else None
        return campo.get("value")

    demanda = val("blk_demanda", "sel_demanda", "option")
    return {
        "escopo": "canal" if tipo == "lembrete" else (val("blk_escopo", "sel_escopo", "option") or "pessoal"),
        "tipo": tipo,
        "demanda_id": int(demanda) if demanda else None,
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
            "hint": _txt("Ex: ambiente (para usar {{ambiente}} no texto). Mesmo nome substitui a lista."),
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
    subtitulo = caminho_demanda(template.get("demanda_id")) or template["categoria"]
    escopo = "Pessoal" if template["escopo"] == "pessoal" else "Canal"

    blocos = [
        {
            "type": "section",
            "block_id": "blk_cabecalho",
            "text": {"type": "mrkdwn", "text": f"*{template['slug']}*\n_{escopo} · {subtitulo}_"},
            "accessory": _botao("Editar", "btn_editar_item", template["id"]),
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
    # Contagem de uso em segundo plano: a gravação no disco não atrasa a tela.
    threading.Thread(target=incrementar_uso, args=(template["id"],), daemon=True).start()
    blocos = [
        {"type": "section", "text": {"type": "mrkdwn", "text": f"```\n{texto_final}\n```"[:2900]}},
        {"type": "context", "elements": [{"type": "mrkdwn", "text": "Use o ícone de copiar da caixa e cole no chat."}]},
    ]
    botoes = [_botao("Alterar valores", "btn_editar_no_modal", template["id"])] if valores_brutos else []
    botoes.append(_botao("Editar snippet", "btn_editar_item", template["id"]))
    blocos.append({"type": "actions", "block_id": "blk_resultado", "elements": botoes})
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
                   f"Demandas de *#{ctx.get('channel_name', '')}*. Cada canal tem as suas, com até 2 níveis. "
                   "Snippets pessoais não usam demandas."}]})

    def linha(d, prefixo):
        n = contagem.get(d["id"], 0)
        return {
            "type": "section",
            "block_id": f"dem_{d['id']}",
            "text": {"type": "mrkdwn", "text": f"{prefixo}*{d['nome']}*  ·  _{n} {'item' if n == 1 else 'itens'}_"},
            "accessory": _botao("Excluir", "btn_excluir_demanda", d["id"], None,
                                f"Excluir a demanda *{d['nome']}*?"),
        }

    arvore = arvore_demandas(channel_id)
    for d in arvore:
        if len(blocos) > 85:
            break
        blocos.append(linha(d, ""))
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
# FLUXOS AUTOMÁTICOS (comando de fluxos)
# ==============================================================================
def montar_view_fluxos(ctx: dict, aviso: str = None) -> dict:
    blocos = []
    _aviso(blocos, aviso)
    blocos.append({"type": "context", "elements": [{"type": "mrkdwn", "text":
                   "O bot lê as mensagens novas deste canal. Se uma citar o projeto Jira e/ou as palavras de um "
                   "fluxo, ele responde na thread ou te sugere a resposta no privado. "
                   "O bot precisa estar no canal."}]})

    if not _em_canal(ctx):
        blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": f"Use `{COMANDO_FLUXOS}` dentro de um canal."}})
    else:
        fluxos = listar_fluxos(ctx.get("channel_id", ""))
        for f in fluxos[:40]:
            tpl = buscar_template_por_id(f["template_id"])
            status = "Ativo" if f["ativo"] else "Pausado"
            modo = "responde na thread" if f["modo"] == "responder" else "sugere no privado"
            regras = []
            if f["projetos"]:
                regras.append("Projetos: " + ", ".join(f"`{p}`" for p in f["projetos"]))
            if f["palavras"]:
                regras.append("Palavras: " + ", ".join(f"`{p}`" for p in f["palavras"]))
            resposta = tpl["slug"] if tpl else "_snippet excluído_"
            blocos.append(
                {
                    "type": "section",
                    "block_id": f"flx_{f['id']}",
                    "text": {"type": "mrkdwn", "text": (
                        f"*{f['nome']}*  ·  {status}  ·  {modo}\n"
                        f"{' · '.join(regras)}\nResposta: {resposta}  ·  _{f['usos']} usos_"
                    )[:2900]},
                    "accessory": _botao("Editar", "btn_editar_fluxo", f["id"]),
                }
            )
        if not fluxos:
            blocos.append({"type": "section", "text": {"type": "mrkdwn", "text": "_Nenhum fluxo neste canal ainda._"}})
        blocos.append({"type": "actions", "block_id": "blk_fluxos",
                       "elements": [_botao("Novo fluxo", "btn_novo_fluxo", "novo", "primary")]})

    return {
        "type": "modal",
        "callback_id": "modal_fluxos",
        "private_metadata": _meta({**ctx, "app": "fluxos"}, {"t": "fluxos"}),
        "title": _txt("Fluxos automáticos", 24),
        "close": _fechar(ctx),
        "blocks": blocos,
    }


def montar_view_cadastro_fluxo(ctx: dict, fluxo: dict = None) -> dict:
    snippets = listar_snippets_canal(ctx.get("channel_id", ""))
    if not snippets:
        return montar_view_mensagem(
            "Novo fluxo",
            "Este canal ainda não tem *snippets de canal*. Crie um no `/t` em *Gerenciar > Novo snippet* "
            "(visibilidade *Do canal*) e depois volte aqui.",
            ctx,
        )
    fluxo = fluxo or {}
    opcoes_snip = []
    for s in snippets[:100]:
        caminho = caminho_demanda(s["demanda_id"])
        opcoes_snip.append(_opcao(s["slug"] + (f"  ({caminho})" if caminho else ""), s["id"]))
    el_snip = {"type": "static_select", "action_id": "sel_snippet", "options": opcoes_snip,
               "placeholder": _txt("Qual snippet o bot deve usar?")}
    inicial = next((o for o in opcoes_snip if o["value"] == str(fluxo.get("template_id"))), None)
    if inicial:
        el_snip["initial_option"] = inicial

    opcoes_modo = [
        _opcao("Sugerir: me manda no privado para eu revisar", "sugerir"),
        _opcao("Responder direto na thread da mensagem", "responder"),
    ]
    opcao_ativo = _opcao("Fluxo ativo", "ativo")
    el_ativo = {"type": "checkboxes", "action_id": "chk_ativo", "options": [opcao_ativo]}
    if fluxo.get("ativo", True):
        el_ativo["initial_options"] = [opcao_ativo]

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
        {"type": "input", "block_id": "blk_ativo", "optional": True, "label": _txt("Status"), "element": el_ativo},
        {"type": "context", "elements": [{"type": "mrkdwn", "text":
         "Preencha projetos, palavras ou os dois. `{{link_jira}}` e `{{projeto}}` do snippet são preenchidos com "
         "o card/projeto citado; se faltar algum campo, o bot só sugere no privado."}]},
    ]
    if fluxo.get("id"):
        blocos.append({"type": "actions", "block_id": "blk_excluir",
                       "elements": [_botao("Excluir", "btn_excluir_fluxo", fluxo["id"], "danger",
                                           f"Excluir o fluxo *{fluxo['nome']}*?")]})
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
    if t == "lembrete" and descritor.get("id"):
        return montar_view_lembrete(int(descritor["id"]), ctx, aviso=aviso)
    if t == "preencher" and descritor.get("id"):
        template = buscar_template_por_id(int(descritor["id"]))
        if template and any(v not in VARIAVEIS_AUTOMATICAS for v in extrair_variaveis(template["corpo"])):
            return montar_view_preenchimento(template, ctx)
    if t == "gerenciar":
        return montar_view_gerenciar(ctx, aviso=aviso)
    if t == "fluxos":
        return montar_view_fluxos(ctx, aviso=aviso)
    if t == "demandas":
        return montar_view_demandas_admin(ctx, aviso=aviso)
    if t == "listas":
        return montar_view_cadastro_opcoes(ctx, aviso=aviso)
    if ctx.get("app") == "notas":
        return montar_view_notas(ctx, aviso=aviso)
    if ctx.get("app") == "fluxos":
        return montar_view_fluxos(ctx, aviso=aviso)
    return montar_view_busca_dinamica(user_id, ctx, aviso_topo=aviso)


