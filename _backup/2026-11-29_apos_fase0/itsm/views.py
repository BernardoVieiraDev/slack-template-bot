"""Builders de modais (Block Kit). Funções que retornam payloads para views.open/update."""
import json

from .config import ICONES_ESCOPO
from .db import buscar_top_templates, incrementar_uso, obter_todas_listas_opcoes
from .motor import VARIAVEIS_AUTOMATICAS, extrair_variaveis, is_canal_compartilhado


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
