# AGENTS.md — Guia de Arquitetura e Regras para IA

Este arquivo documenta a arquitetura interna, os contratos da API do Slack e as restrições de banco de dados do projeto para orientar qualquer edição futura no código.

---

## 1. Visão Geral da Arquitetura

`app_v2.py` é só o ponto de entrada (cria o `App`, chama `registrar_listeners(app)` e `init_db()`). O código fica no pacote `itsm/`:

1. **`itsm/config.py`:** `DB_PATH` (raiz do projeto, sobrescrevível via env `ITSM_DB_PATH`), `JIRA_BASE_URL`, nomes dos comandos `COMANDO_SNIPPETS` (`/t`), `COMANDO_NOTAS` (`/notas`), `COMANDO_FLUXOS` (`/fluxos`).
2. **`itsm/db.py`:** CRUD de `templates`, `demandas`, `listas_opcoes`, `fluxos`; migração automática via `PRAGMA table_info` em `init_db()` (idempotente).
3. **`itsm/motor.py`:** Extração de `{{variáveis}}`, fuso horário (`users.info`), normalização de chaves Jira e renderização.
4. **`itsm/fluxos.py`:** Funções puras de reconhecimento (projeto por chave `GMUD-123` ou nome, palavras-chave sem acento) e escolha do fluxo mais específico.
5. **`itsm/views.py`:** Funções `montar_view_*` que retornam payloads. Não importam o Slack Bolt. `montar_tela(descritor, ...)` reconstrói uma tela a partir do descritor salvo.
6. **`itsm/listeners.py`:** `registrar_listeners(app)`: os três comandos, ações, submissões e `@app.event("message")` (bot dos fluxos).

**Atalho de mensagem `responder_com_snippet`** (`ATALHO_RESPONDER`): comandos `/` de apps não funcionam em threads; o atalho do menu ⋮ funciona. Abre a tela do `/t` com `ctx["msg"] = {autor, chaves}` (cards citados), que `_base`/`_meta` propagam; `_montar_snippet` pré-preenche campos de Jira/projeto e, se completar todos, vai direto à mensagem pronta. Não posta nada em nome do usuário.

**Três comandos separados (decisão do dono do projeto):** `/t` = só snippets; `/notas` = só notas (tipo `'lembrete'` no banco); `/fluxos` = só fluxos. Não misture: a busca e a navegação por demanda de cada comando filtram pelo tipo (`demandas_com_itens`, `pesquisar_templates_dinamico(tipo=...)`). Na interface o tipo `'lembrete'` é chamado de **nota**.

---

## 2. Esquema do Banco de Dados (`templates.db`)

* **`templates`:** `id`, `escopo` (`'pessoal'` | `'canal'`; o antigo `'universal'` não é mais exibido), `user_id`, `channel_id`, `slug`, `categoria`, `corpo`, `usos`, mais:
  * `tipo` (TEXT NOT NULL DEFAULT `'snippet'`): `'snippet'` ou `'lembrete'`. **Lembretes só existem em canal e sempre têm demanda.**
  * `demanda_id` (INTEGER, NULL permitido): **só itens de canal** usam demanda; pessoais ficam sempre NULL. Para itens de canal, `categoria` guarda o caminho da demanda (ex: `Aprovações › GCT`) para a busca.
* **`demandas`:** **por canal** (`channel_id`), `id`, `parent_id` (NULL = nível 1; **máximo 2 níveis**), `nome`, `ordem`. Só é excluída se não tiver itens nem subtipos.
* **`fluxos`:** `id`, `channel_id`, `nome`, `projetos_json`, `palavras_json` (ao menos um dos dois não vazio), `template_id` (snippet de canal), `modo` (`'sugerir'` | `'responder'`), `ativo`, `criado_por` (recebe as sugestões por DM), `usos`. Excluir um template pausa os fluxos que o usam.
* **`listas_opcoes`:** `nome` (TEXT PK), `opcoes_json`.
* **`usuarios_inicializados`:** `user_id` (TEXT PK).

> **Regra de Migração:** Nunca use `NULL` em `user_id` ou `channel_id`; use sempre `''`. `init_db()` corrige linhas legadas.

---

## 3. Navegação, Contexto e Estado (`private_metadata`)

Cliques dentro de modais não enviam o `channel_id` de origem, então todo modal carrega em `private_metadata`:

```json
{"app": "notas", "channel_id": "...", "channel_name": "...", "tela": {"t": "demanda", "id": 3}, "pilha": [{"t": "home"}]}
```

* `app`: qual comando abriu (`snippets`, `notas`, `fluxos`); decide o que a tela de demanda mostra e qual é a tela inicial em `montar_tela`. `tela`: descritor da própria tela; `pilha`: descritores das telas abaixo dela. Use sempre `_extrair_contexto_view(view)` e `_base(ctx, pilha)`.
* **Abrir tela nova:** `_abrir(client, body, montar)` → `views.push` (o "fechar" vira **Voltar**). Com 3 telas na pilha (limite do Slack) faz `views.update` na atual e grava `substituiu` (a tela trocada), para onde `_concluir` volta ao salvar.
* **Trocar a tela atual:** `_substituir(...)`.
* **Após salvar:** `_concluir(...)` → `ack()` fecha a tela e atualiza `previous_view_id` com `montar_tela(pilha[-1])` + aviso; na raiz, `ack(response_action="update")` com a tela padrão.
* **Após excluir:** `_apos_excluir(...)` → a tela atual vira uma confirmação e a anterior é atualizada (pulando telas do item excluído).
* **Padrão visual (decisão do dono do projeto):** sem menus "..." (`overflow`), sem emojis decorativos, sem botões "← Voltar". No `/t`, gestão só pelo botão **Gerenciar** (tela de menu cuja opção *substitui* a tela). Itens têm botão **Editar**; **Excluir** fica dentro da edição. Demanda nova só se cria em *Gerenciar > Demandas do canal*, nunca no formulário de cadastro. Cada nota tem tela própria (`montar_view_lembrete`).
* Formulário de cadastro: `sel_escopo` e `rad_tipo` usam `dispatch_action` para redesenhar o modal; `ler_rascunho_cadastro(state)` preserva o que foi digitado.
* **Telas iniciais (`/t` e `/notas`):** a busca é o primeiro bloco (título "Buscar snippet"/"Buscar nota" + `actions` só com o `external_select`, tamanho padrão, abre ao escolher); o menu de tipo de demanda fica abaixo. **Não use bloco `input` nas telas de navegação** (decisão do dono do projeto): a barra larga atrapalha e o Slack mostra "Are you sure you want to leave?" ao fechar telas com input alterado. Inputs só em formulários.
* **Medir lentidão:** `ITSM_LOG_TEMPOS=1` no `.env` faz o `app_v2.py` registrar cada evento recebido e o tempo de cada chamada à API do Slack.
* **Ordem:** dentro de um canal, itens do canal vêm antes dos pessoais (`prioridade` canal=1), depois os mais usados. Vale para busca, "Mais usados" e `/t <nome>`.
* **Desempenho (meta: seleção sem atraso perceptível):** não chame a API do Slack no caminho da seleção. O fuso de `{{saudacao}}` fica em cache (`motor._CACHE_FUSO`, 6 h) e é aquecido em segundo plano ao abrir o comando (`aquecer_fuso`). `incrementar_uso` roda em thread. `garantir_templates_iniciais` tem cache em memória.
* `is_canal_compartilhado(channel_id, channel_name)`: `C...`/`G...` e não `directmessage`.

---

## 4. Restrições Críticas da API do Slack (Evite Erros `invalid_arguments`)

Ao editar qualquer bloco UI (`montar_view_*`), respeite rigorosamente os limites do Slack Block Kit:

1. **Atributo `value` de botões:** Nunca pode ser string vazia `""` (exige `len >= 1`). Use placeholders explícitos como `"busca"` ou `"novo"`.
2. **Título do Modal (`title.text`):** Máximo de **24 caracteres** (`[:24]`).
3. **Texto de opções (`plain_text` em `static_select` / `external_select`):** Máximo de **75 caracteres** (`[:75]`).
4. **Botões de Acesso Rápido:** `limite=4` em `buscar_top_templates` (só snippets), `"style": "primary"`, `action_id` `btn_atalho_rapido_{idx}`.
5. **Single Socket Connection:** Apenas uma instância do script pode rodar por vez com o mesmo `SLACK_APP_TOKEN`.
6. **Pilha de modais:** máximo 3 views; `action_id` precisa ser único só dentro do bloco (`block_id` único na view).
7. **Option groups:** até 100. **Section text:** até 3000 caracteres. **Botão como `accessory`:** só 1 por section.