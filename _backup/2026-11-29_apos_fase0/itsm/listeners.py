"""Listeners do Slack (comandos, ações, opções e submissões de modais)."""
import json
import re

from .config import ICONES_ESCOPO
from .db import (
    buscar_template_por_id,
    buscar_template_por_prefixo,
    excluir_template_por_id,
    pesquisar_templates_dinamico,
    salvar_lista_opcoes,
    salvar_template,
)
from .motor import (
    VARIAVEIS_AUTOMATICAS,
    extrair_variaveis,
    normalizar_e_validar_campo,
    obter_valores_automaticos,
    renderizar_mensagem,
)
from .views import (
    _extrair_contexto_view,
    montar_view_busca_dinamica,
    montar_view_cadastro,
    montar_view_cadastro_opcoes,
    montar_view_preenchimento,
    montar_view_resultado_copia,
)


def registrar_listeners(app):
    """Registra todos os handlers no app Bolt."""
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
