"""Listeners do Slack: comando /t, navegação entre telas, submissões e o bot de fluxos."""
import json
import logging
import re

from .config import ATALHO_RESPONDER, COMANDO_FLUXOS, COMANDO_NOTAS, COMANDO_SNIPPETS
from .db import (
    buscar_fluxo,
    buscar_template_por_id,
    buscar_template_por_prefixo,
    caminho_demanda,
    criar_demanda_por_caminho,
    excluir_demanda,
    excluir_fluxo,
    excluir_template_por_id,
    incrementar_uso_fluxo,
    listar_fluxos,
    pesquisar_templates_dinamico,
    salvar_fluxo,
    salvar_lista_opcoes,
    salvar_template,
)
from .fluxos import escolher_fluxo, extrair_chaves_jira, valores_da_mensagem
from .motor import (
    VARIAVEIS_AUTOMATICAS,
    aquecer_fuso,
    extrair_variaveis,
    normalizar_e_validar_campo,
    obter_valores_automaticos,
    renderizar_mensagem,
)
from .views import (
    MAX_PILHA,
    _extrair_contexto_view,
    ler_rascunho_cadastro,
    montar_tela,
    montar_view_busca_dinamica,
    montar_view_cadastro,
    montar_view_cadastro_fluxo,
    montar_view_cadastro_opcoes,
    montar_view_demanda,
    montar_view_demandas_admin,
    montar_view_fluxos,
    montar_view_gerenciar,
    montar_view_lembrete,
    montar_view_mensagem,
    montar_view_notas,
    montar_view_preenchimento,
    montar_view_resultado_copia,
)

log = logging.getLogger(__name__)
PALAVRAS_RESERVADAS = ("novo", "nova", "opcoes", "parametros")


# ==============================================================================
# NAVEGAÇÃO
# ==============================================================================
def _base(ctx: dict, pilha: list) -> dict:
    base = {"app": ctx.get("app", "snippets"), "channel_id": ctx.get("channel_id", ""),
            "channel_name": ctx.get("channel_name", ""), "pilha": pilha}
    if ctx.get("msg"):
        base["msg"] = ctx["msg"]  # mensagem respondida pelo atalho (cards citados, autor)
    return base


def _abrir(client, body, montar):
    """Abre uma tela nova por cima da atual (fechar = voltar). No limite do Slack, substitui."""
    ctx = _extrair_contexto_view(body["view"])
    if len(ctx["pilha"]) + 1 < MAX_PILHA:
        client.views_push(trigger_id=body["trigger_id"], view=montar(_base(ctx, ctx["pilha"] + [ctx["tela"]])))
    else:
        # Pilha cheia: a tela nova ocupa o lugar da atual e lembra qual era, para voltar a ela ao salvar.
        novo = {**_base(ctx, ctx["pilha"]), "substituiu": ctx["tela"]}
        client.views_update(view_id=body["view"]["id"], view=montar(novo))


def _substituir(client, body, montar):
    """Troca a tela atual mantendo a mesma posição na pilha."""
    ctx = _extrair_contexto_view(body["view"])
    client.views_update(view_id=body["view"]["id"], view=montar(_base(ctx, ctx["pilha"])))


def _concluir(ack, body, client, user_id: str, ctx: dict, aviso: str, padrao: dict):
    """Após salvar: fecha a tela e atualiza a anterior com o aviso. Na raiz, mostra `padrao`."""
    anterior_id = body["view"].get("previous_view_id")
    if ctx.get("substituiu"):
        ack(response_action="update", view=montar_tela(ctx["substituiu"], user_id, _base(ctx, ctx["pilha"]), aviso))
    elif ctx["pilha"] and anterior_id:
        ack()
        try:
            client.views_update(
                view_id=anterior_id,
                view=montar_tela(ctx["pilha"][-1], user_id, _base(ctx, ctx["pilha"][:-1]), aviso),
            )
        except Exception:
            log.exception("Falha ao atualizar a tela anterior")
    else:
        ack(response_action="update", view=montar_tela(padrao, user_id, _base(ctx, []), aviso))


def _apos_excluir(client, body, user_id: str, aviso: str, eh_tela_excluida=lambda d: False):
    """A tela atual vira uma confirmação; a anterior é atualizada (pulando telas do item excluído)."""
    ctx = _extrair_contexto_view(body["view"])
    pilha = ctx["pilha"]
    anterior_id = body["view"].get("previous_view_id")
    restantes = [d for d in pilha if not eh_tela_excluida(d)]
    destino = restantes[-1] if restantes else {"t": "home"}
    if anterior_id and pilha:
        try:
            client.views_update(view_id=anterior_id, view=montar_tela(destino, user_id, _base(ctx, pilha[:-1]), aviso))
        except Exception:
            log.exception("Falha ao atualizar a tela anterior")
        _substituir(client, body, lambda c: montar_view_mensagem("Excluído", aviso, c))
    else:
        _substituir(client, body, lambda c: montar_tela(destino, user_id, c, aviso))


def _memo(funcao):
    cache = {}

    def chamar(chave):
        if chave not in cache:
            cache[chave] = funcao(chave)
        return cache[chave]

    return chamar


def _vars_manuais(template: dict) -> list[str]:
    return [v for v in extrair_variaveis(template["corpo"]) if v not in VARIAVEIS_AUTOMATICAS]


def _tela_do_item(template: dict, client, user_id: str):
    """Retorna função montar(ctx) para abrir um item (snippet ou lembrete)."""
    if template.get("tipo") == "lembrete":
        return lambda ctx: montar_view_lembrete(template["id"], ctx)
    return lambda ctx: _montar_snippet(template, ctx, client, user_id)


def _montar_snippet(template: dict, ctx: dict, client, user_id: str) -> dict:
    """Snippet sem campos → mensagem pronta. Com campos → preencher, já com o card/projeto da
    mensagem respondida (atalho); se todos os campos saírem preenchidos, vai direto ao resultado."""
    manuais = _vars_manuais(template)
    valores = obter_valores_automaticos(client, user_id)
    if not manuais:
        _, texto = renderizar_mensagem(template["corpo"], valores)
        return montar_view_resultado_copia(template, ctx, texto, {})

    chaves = (ctx.get("msg") or {}).get("chaves") or []
    iniciais = valores_da_mensagem(manuais, " ".join(chaves), None) if chaves else {}
    if iniciais and all(v in iniciais for v in manuais):
        validos = {}
        for var, bruto in iniciais.items():
            ok, valor = normalizar_e_validar_campo(var, bruto)
            if not ok:
                break
            validos[var] = valor
        else:
            ok, texto = renderizar_mensagem(template["corpo"], {**valores, **validos})
            if ok:
                return montar_view_resultado_copia(template, ctx, texto, iniciais)
    return montar_view_preenchimento(template, ctx, iniciais)


def _abrir_item(client, body, template_id: int):
    template = buscar_template_por_id(int(template_id))
    if template:
        _abrir(client, body, _tela_do_item(template, client, body["user"]["id"]))


def _valor_acao(body) -> str:
    acao = body["actions"][0]
    if "selected_option" in acao:
        return (acao.get("selected_option") or {}).get("value", "")
    return acao.get("value", "")


def registrar_listeners(app):
    """Registra todos os handlers no app Bolt."""

    # ------------------------------------------------------------------ /t
    def _ctx_comando(body, app_nome: str) -> dict:
        return {"app": app_nome, "channel_id": body.get("channel_id", ""),
                "channel_name": body.get("channel_name", ""), "pilha": []}

    @app.command(COMANDO_NOTAS)
    def comando_notas(ack, body, client, respond):
        """Notas de processo do canal."""
        ack()
        aquecer_fuso(client, body["user_id"])
        ctx = _ctx_comando(body, "notas")
        texto = (body.get("text") or "").strip()
        abrir = lambda view: client.views_open(trigger_id=body["trigger_id"], view=view)  # noqa: E731
        if not texto:
            return abrir(montar_view_notas(ctx))
        if texto.lower() in ("nova", "novo"):
            return abrir(montar_view_cadastro(ctx, rascunho={"tipo": "lembrete"}))
        nota, _ = buscar_template_por_prefixo(body["user_id"], ctx["channel_id"], texto, tipo="lembrete")
        if not nota:
            return respond(f"Nenhuma nota `{texto}` neste canal. Digite `{COMANDO_NOTAS}` para ver as notas.")
        abrir(montar_view_lembrete(nota["id"], ctx))

    @app.command(COMANDO_FLUXOS)
    def comando_fluxos(ack, body, client):
        """Fluxos automáticos do canal."""
        ack()
        client.views_open(trigger_id=body["trigger_id"], view=montar_view_fluxos(_ctx_comando(body, "fluxos")))

    @app.shortcut(ATALHO_RESPONDER)
    def atalho_responder(ack, body, client):
        """Atalho de mensagem (menu ⋮): abre os snippets a partir de qualquer mensagem, inclusive em threads.
        Comandos de barra de apps não funcionam em threads no Slack; atalhos de mensagem funcionam."""
        ack()
        user_id = body["user"]["id"]
        aquecer_fuso(client, user_id)
        canal = body.get("channel") or {}
        mensagem = body.get("message") or {}
        ctx = {
            "app": "snippets",
            "channel_id": canal.get("id", ""),
            "channel_name": canal.get("name", ""),
            "pilha": [],
            "msg": {"autor": mensagem.get("user", ""), "chaves": extrair_chaves_jira(mensagem.get("text", ""))[:3]},
        }
        client.views_open(trigger_id=body["trigger_id"], view=montar_view_busca_dinamica(user_id, ctx))

    @app.command(COMANDO_SNIPPETS)
    def comando_principal(ack, body, client, respond):
        """Snippets (pessoais e do canal)."""
        ack()
        user_id = body["user_id"]
        trigger_id = body["trigger_id"]
        aquecer_fuso(client, user_id)
        ctx = _ctx_comando(body, "snippets")
        texto = (body.get("text") or "").strip()
        cmd = texto.lower()

        def abrir(view):
            client.views_open(trigger_id=trigger_id, view=view)

        if not texto:
            return abrir(montar_view_busca_dinamica(user_id, ctx))
        if cmd == "novo":
            return abrir(montar_view_cadastro(ctx))
        if cmd in ("opcoes", "parametros"):
            return abrir(montar_view_cadastro_opcoes(ctx))

        template, arg_rapido = buscar_template_por_prefixo(user_id, ctx["channel_id"], texto)
        if not template:
            return respond(f"Nenhum snippet `{texto}` encontrado aqui. Digite `{COMANDO_SNIPPETS}` para abrir sua biblioteca.")

        vars_manuais = _vars_manuais(template)
        if arg_rapido and len(vars_manuais) == 1:
            var_unica = vars_manuais[0]
            valido, resultado = normalizar_e_validar_campo(var_unica, arg_rapido)
            if valido:
                valores = obter_valores_automaticos(client, user_id)
                valores[var_unica] = resultado
                ok, texto_final = renderizar_mensagem(template["corpo"], valores)
                if ok:
                    return abrir(montar_view_resultado_copia(template, ctx, texto_final, {var_unica: arg_rapido}))
        if vars_manuais:
            iniciais = {vars_manuais[0]: arg_rapido} if arg_rapido else {}
            return abrir(montar_view_preenchimento(template, ctx, iniciais))

        abrir(_tela_do_item(template, client, user_id)(ctx))

    # ------------------------------------------------------------------ busca
    @app.options("sel_template_dinamico")
    def autocompletar_templates(ack, body, payload):
        user_id = body["user"]["id"]
        ctx = _extrair_contexto_view(body.get("view", {}))
        resultados = pesquisar_templates_dinamico(user_id, ctx["channel_id"], payload.get("value", ""), tipo="snippet")

        grupos: dict[str, list] = {}
        caminho = _memo(caminho_demanda)
        for t in resultados:
            if t["escopo"] == "pessoal":
                grupo = "Seus snippets"
                extra = f" · {t['categoria']}" if t["categoria"] else ""
            else:
                grupo = f"Canal · {caminho(t['demanda_id']) or 'Geral'}"
                extra = ""
            texto = f"{t['slug']}{extra}"
            grupos.setdefault(grupo, []).append({"text": {"type": "plain_text", "text": texto[:75]}, "value": str(t["id"])})

        if not grupos:
            return ack(options=[])
        ack(option_groups=[{"label": {"type": "plain_text", "text": g[:75]}, "options": o} for g, o in grupos.items()])

    @app.options("sel_nota_busca")
    def autocompletar_notas(ack, body, payload):
        ctx = _extrair_contexto_view(body.get("view", {}))
        resultados = pesquisar_templates_dinamico(body["user"]["id"], ctx["channel_id"], payload.get("value", ""),
                                                  tipo="lembrete")
        grupos: dict[str, list] = {}
        caminho = _memo(caminho_demanda)
        for t in resultados:
            grupo = caminho(t["demanda_id"]) or "Geral"
            grupos.setdefault(grupo, []).append({"text": {"type": "plain_text", "text": t["slug"][:75]}, "value": str(t["id"])})
        if not grupos:
            return ack(options=[])
        ack(option_groups=[{"label": {"type": "plain_text", "text": g[:75]}, "options": o} for g, o in grupos.items()])

    @app.action(re.compile(r"^(sel_template_dinamico|sel_nota_busca)$"))
    def acao_busca_selecionada(ack, body, client):
        ack()
        valor = _valor_acao(body)
        if valor.isdigit():
            _abrir_item(client, body, int(valor))

    @app.action(re.compile(r"^btn_(atalho_rapido|item)_\d+$"))
    def acao_botao_item(ack, body, client):
        ack()
        _abrir_item(client, body, int(body["actions"][0]["value"]))

    # ------------------------------------------------------------------ demandas
    @app.action("sel_demanda_nav")
    def acao_navegar_demanda(ack, body, client):
        ack()
        valor = _valor_acao(body)
        if valor.isdigit():
            _abrir(client, body, lambda ctx: montar_view_demanda(int(valor), ctx))

    @app.action(re.compile(r"^btn_demanda_\d+$"))
    def acao_abrir_subdemanda(ack, body, client):
        ack()
        demanda_id = int(body["actions"][0]["value"])
        _abrir(client, body, lambda ctx: montar_view_demanda(demanda_id, ctx))

    @app.action(re.compile(r"^btn_add_(snippet|lembrete)$"))
    def acao_adicionar_na_demanda(ack, body, client):
        ack()
        acao = body["actions"][0]
        rascunho = {"escopo": "canal", "tipo": acao["action_id"].replace("btn_add_", ""), "demanda_id": int(acao["value"])}
        _abrir(client, body, lambda ctx: montar_view_cadastro(ctx, rascunho=rascunho))

    @app.action("btn_excluir_demanda")
    def acao_excluir_demanda(ack, body, client):
        ack()
        ok, msg = excluir_demanda(int(body["actions"][0]["value"]))
        aviso = "✓ Demanda excluída." if ok else f"*Não foi possível excluir:* {msg}"
        _substituir(client, body, lambda ctx: montar_view_demandas_admin(ctx, aviso=aviso))

    @app.view("modal_demandas")
    def handle_nova_demanda(ack, body, view):
        ctx = _extrair_contexto_view(view)
        caminho = view["state"]["values"]["blk_nova_demanda"]["inp_nova_demanda"]["value"] or ""
        ok, resultado = criar_demanda_por_caminho(ctx["channel_id"], caminho)
        if not ok:
            return ack(response_action="errors", errors={"blk_nova_demanda": resultado})
        aviso = f"✓ Demanda *{caminho_demanda(resultado)}* pronta."
        ack(response_action="update", view=montar_view_demandas_admin(_base(ctx, ctx["pilha"]), aviso=aviso))

    # ------------------------------------------------------------------ gerenciar
    @app.action("btn_nova_nota")
    def acao_nova_nota(ack, body, client):
        ack()
        _abrir(client, body, lambda ctx: montar_view_cadastro(ctx, rascunho={"tipo": "lembrete"}))

    @app.action("btn_abrir_demandas")
    def acao_abrir_demandas(ack, body, client):
        ack()
        _abrir(client, body, montar_view_demandas_admin)

    @app.action("btn_gerenciar")
    def acao_gerenciar(ack, body, client):
        ack()
        _abrir(client, body, montar_view_gerenciar)

    @app.action(re.compile(r"^btn_ger_\w+$"))
    def acao_opcao_gerenciar(ack, body, client):
        """Gerenciar é só um menu: a opção escolhida substitui a tela (fechar volta ao início)."""
        ack()
        telas = {
            "novo_snippet": lambda ctx: montar_view_cadastro(ctx),
            "demandas": montar_view_demandas_admin,
            "listas": montar_view_cadastro_opcoes,
        }
        opcao = body["actions"][0]["value"]
        if opcao in telas:
            _substituir(client, body, telas[opcao])

    @app.action("btn_editar_item")
    def acao_editar_item(ack, body, client):
        ack()
        template = buscar_template_por_id(int(body["actions"][0]["value"]))
        if template:
            _abrir(client, body, lambda ctx: montar_view_cadastro(ctx, template))

    @app.action("btn_excluir_item")
    def acao_excluir_item(ack, body, client):
        ack()
        template = buscar_template_por_id(int(body["actions"][0]["value"]))
        if not template:
            return
        excluir_template_por_id(template["id"])
        tid = template["id"]
        _apos_excluir(client, body, body["user"]["id"], f"✓ *{template['slug']}* excluído.",
                      lambda d: d.get("t") in ("lembrete", "preencher") and d.get("id") == tid)

    # ------------------------------------------------------------------ cadastro de snippet/lembrete
    @app.action("sel_escopo")
    def acao_redesenhar_cadastro(ack, body, client):
        """Ao trocar a visibilidade, redesenha o formulário sem perder o que foi digitado."""
        ack()
        view = body["view"]
        meta = json.loads(view.get("private_metadata") or "{}")
        ctx = _extrair_contexto_view(view)
        template = buscar_template_por_id(int(meta["template_id_edicao"])) if meta.get("template_id_edicao") else None
        rascunho = ler_rascunho_cadastro(view["state"]["values"], meta.get("tipo", "snippet"))
        client.views_update(view_id=view["id"], view=montar_view_cadastro(_base(ctx, ctx["pilha"]), template, rascunho))

    @app.view("modal_salvar_template")
    def handle_salvar_template(ack, body, view, client):
        user_id = body["user"]["id"]
        ctx = _extrair_contexto_view(view)
        meta = json.loads(view.get("private_metadata") or "{}")
        template_id_edicao = meta.get("template_id_edicao")
        r = ler_rascunho_cadastro(view["state"]["values"], meta.get("tipo", "snippet"))

        nome_limpo = re.sub(r"\s+", " ", r["slug"].strip())
        if not nome_limpo or nome_limpo.lower() in PALAVRAS_RESERVADAS:
            return ack(response_action="errors", errors={"blk_slug": "Informe um nome válido (evite: novo, nova, opcoes)."})

        escopo = r["escopo"]
        channel_alvo = meta.get("channel_id_original") or ctx.get("channel_id", "")
        if escopo == "canal" and not channel_alvo:
            bloco = "blk_escopo" if "blk_escopo" in view["state"]["values"] else "blk_slug"
            return ack(response_action="errors", errors={bloco: "Abra o comando dentro de um canal para criar itens do canal."})

        tipo, demanda_id, categoria = "snippet", None, r["categoria"].strip() or "Geral"
        if escopo == "canal":
            tipo, demanda_id = r["tipo"], r["demanda_id"]
            if tipo == "lembrete" and not demanda_id:
                bloco = "blk_demanda" if "blk_demanda" in view["state"]["values"] else "blk_slug"
                return ack(response_action="errors", errors={bloco: "Notas precisam de uma demanda. Crie em Demandas do canal."})
            categoria = caminho_demanda(demanda_id) or "Geral"

        ok, resultado = salvar_template(user_id, channel_alvo, escopo, nome_limpo, categoria, r["corpo"],
                                        template_id_edicao=template_id_edicao, tipo=tipo, demanda_id=demanda_id)
        if not ok:
            return ack(response_action="errors", errors={"blk_slug": resultado})

        acao = "atualizado" if template_id_edicao else "salvo"
        aviso = f"✓ {'Nota' if tipo == 'lembrete' else 'Snippet'} *{resultado}* {'atualizada' if tipo == 'lembrete' and template_id_edicao else 'salva' if tipo == 'lembrete' else acao}."
        padrao = {"t": "demanda", "id": demanda_id} if demanda_id else {"t": "home"}
        _concluir(ack, body, client, user_id, ctx, aviso, padrao)

    # ------------------------------------------------------------------ listas de opções
    @app.view("modal_salvar_lista_opcoes")
    def handle_salvar_lista_opcoes(ack, body, view, client):
        ctx = _extrair_contexto_view(view)
        valores = view["state"]["values"]
        nome = valores["blk_nome_lista"]["inp_nome_lista"]["value"] or ""
        itens_brutos = valores["blk_itens_lista"]["inp_itens_lista"]["value"] or ""

        if not re.match(r"^[a-zA-Z0-9_]+$", nome.strip()):
            return ack(response_action="errors", errors={"blk_nome_lista": "Use apenas letras, números ou underline (sem espaços)."})
        opcoes = [item.strip() for item in itens_brutos.split(",") if item.strip()]
        if not opcoes:
            return ack(response_action="errors", errors={"blk_itens_lista": "Informe pelo menos uma opção."})

        salvar_lista_opcoes(nome, opcoes)
        _concluir(ack, body, client, body["user"]["id"], ctx, f"✓ Lista `{{{{{nome.strip().lower()}}}}}` salva.", {"t": "listas"})

    # ------------------------------------------------------------------ preencher e resultado
    @app.view("modal_preencher_template")
    def handle_preencher_template(ack, body, view, client):
        user_id = body["user"]["id"]
        ctx = _extrair_contexto_view(view)
        meta = json.loads(view["private_metadata"])
        template = buscar_template_por_id(int(meta["template_id"]))
        if not template:
            return ack(response_action="update", view=montar_view_mensagem("Ops", "Esse snippet foi excluído.", ctx))
        estado = view["state"]["values"]

        erros = {}
        valores_validados = obter_valores_automaticos(client, user_id)
        valores_brutos = {}
        for block_id, campos in estado.items():
            if not block_id.startswith("blk_") or f"inp_{block_id[4:]}" not in campos:
                continue
            nome_var = block_id[4:]
            dados_campo = campos[f"inp_{nome_var}"]
            if dados_campo["type"] == "static_select":
                selecionado = dados_campo.get("selected_option")
                valor_bruto = selecionado["value"] if selecionado else ""
            else:
                valor_bruto = dados_campo.get("value") or ""

            valores_brutos[nome_var] = valor_bruto
            ok, resultado = normalizar_e_validar_campo(nome_var, valor_bruto)
            if ok:
                valores_validados[nome_var] = resultado
            else:
                erros[block_id] = resultado

        if erros:
            return ack(response_action="errors", errors=erros)
        ok_render, texto_final = renderizar_mensagem(template["corpo"], valores_validados)
        if not ok_render:
            primeiro = next((b for b in estado if b.startswith("blk_")), "blk_cabecalho")
            return ack(response_action="errors", errors={primeiro: texto_final})

        ack(response_action="update", view=montar_view_resultado_copia(template, _base(ctx, ctx["pilha"]), texto_final, valores_brutos))

    @app.action("btn_editar_no_modal")
    def acao_alterar_valores(ack, body, client):
        ack()
        meta = json.loads(body["view"].get("private_metadata") or "{}")
        template = buscar_template_por_id(int(meta.get("template_id") or body["actions"][0]["value"]))
        if template:
            _substituir(client, body, lambda ctx: montar_view_preenchimento(template, ctx, meta.get("valores") or {}))

    # ------------------------------------------------------------------ fluxos (/t fluxos)
    @app.action("btn_novo_fluxo")
    def acao_novo_fluxo(ack, body, client):
        ack()
        _abrir(client, body, montar_view_cadastro_fluxo)

    @app.action("btn_editar_fluxo")
    def acao_editar_fluxo(ack, body, client):
        ack()
        fluxo = buscar_fluxo(int(body["actions"][0]["value"]))
        if fluxo:
            _abrir(client, body, lambda ctx: montar_view_cadastro_fluxo(ctx, fluxo))

    @app.action("btn_excluir_fluxo")
    def acao_excluir_fluxo(ack, body, client):
        ack()
        fluxo = buscar_fluxo(int(body["actions"][0]["value"]))
        if fluxo:
            excluir_fluxo(fluxo["id"])
            _apos_excluir(client, body, body["user"]["id"], f"✓ Fluxo *{fluxo['nome']}* excluído.")

    @app.view("modal_salvar_fluxo")
    def handle_salvar_fluxo(ack, body, view, client):
        user_id = body["user"]["id"]
        ctx = _extrair_contexto_view(view)
        meta = json.loads(view.get("private_metadata") or "{}")
        v = view["state"]["values"]

        def lista(bloco, acao):
            return [x.strip() for x in (v[bloco][acao].get("value") or "").split(",") if x.strip()]

        nome = (v["blk_nome"]["inp_nome"].get("value") or "").strip()
        projetos, palavras = lista("blk_projetos", "inp_projetos"), lista("blk_palavras", "inp_palavras")
        snippet = v["blk_snippet"]["sel_snippet"].get("selected_option")
        modo = (v["blk_modo"]["rad_modo"].get("selected_option") or {}).get("value", "sugerir")
        ativo = bool(v.get("blk_ativo", {}).get("chk_ativo", {}).get("selected_options"))

        erros = {}
        if not nome:
            erros["blk_nome"] = "Dê um nome ao fluxo."
        if not projetos and not palavras:
            erros["blk_projetos"] = "Informe projetos, palavras-chave ou os dois."
        if not snippet:
            erros["blk_snippet"] = "Escolha a resposta."
        if erros:
            return ack(response_action="errors", errors=erros)

        salvar_fluxo(ctx["channel_id"], nome, projetos, palavras, int(snippet["value"]), modo, user_id,
                     fluxo_id=meta.get("fluxo_id"), ativo=ativo)
        _concluir(ack, body, client, user_id, ctx, f"✓ Fluxo *{nome}* salvo.", {"t": "fluxos"})

    # ------------------------------------------------------------------ bot: lê mensagens do canal
    @app.event("message")
    def ao_receber_mensagem(event, client):
        if event.get("subtype") or event.get("bot_id") or event.get("thread_ts"):
            return
        channel_id, texto, autor = event.get("channel", ""), event.get("text", ""), event.get("user", "")
        if not texto or not autor:
            return
        fluxos = listar_fluxos(channel_id, apenas_ativos=True)
        if not fluxos:
            return
        fluxo, projeto = escolher_fluxo(fluxos, texto)
        if not fluxo:
            return
        template = buscar_template_por_id(fluxo["template_id"])
        if not template:
            return

        valores = obter_valores_automaticos(client, autor)
        for var, bruto in valores_da_mensagem(_vars_manuais(template), texto, projeto).items():
            ok, valor = normalizar_e_validar_campo(var, bruto)
            if ok:
                valores[var] = valor
        completo, resposta = renderizar_mensagem(template["corpo"], valores)
        incrementar_uso_fluxo(fluxo["id"])

        if fluxo["modo"] == "responder" and completo:
            client.chat_postMessage(
                channel=channel_id,
                thread_ts=event["ts"],
                text=f"{resposta}\n\n_Resposta automática · {fluxo['nome']}_",
            )
            return

        if not fluxo["criado_por"]:
            return
        try:
            link = client.chat_getPermalink(channel=channel_id, message_ts=event["ts"])["permalink"]
        except Exception:
            link = f"<#{channel_id}>"
        if completo:
            corpo = f"```\n{resposta}\n```"
        else:
            corpo = f"{resposta}. Rascunho:\n```\n{template['corpo']}\n```"
        projeto_txt = f" (projeto *{projeto}*)" if projeto else ""
        client.chat_postMessage(
            channel=fluxo["criado_por"],
            text=f"O fluxo *{fluxo['nome']}* reconheceu uma mensagem de <@{autor}>{projeto_txt}: {link}\n"
                 f"Sugestão de resposta:\n{corpo}",
        )
