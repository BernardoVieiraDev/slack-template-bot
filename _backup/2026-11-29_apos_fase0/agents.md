# AGENTS.md — Guia de Arquitetura e Regras para IA

Este arquivo documenta a arquitetura interna, os contratos da API do Slack e as restrições de banco de dados do projeto para orientar qualquer edição futura no código.

---

## 1. Visão Geral da Arquitetura

`app_v2.py` é só o ponto de entrada (cria o `App`, chama `registrar_listeners(app)` e `init_db()`). O código fica no pacote `itsm/`:

1. **`itsm/config.py`:** `DB_PATH` (raiz do projeto, sobrescrevível via env `ITSM_DB_PATH`), `JIRA_BASE_URL`, `ICONES_ESCOPO`.
2. **`itsm/db.py`:** CRUD de `templates`, `listas_opcoes` e `demandas`, controle de inicialização por usuário e migração automática via `PRAGMA table_info`.
3. **`itsm/motor.py`:** Extração via regex `\{\{([a-zA-Z0-9_]+)\}\}`, fuso horário (`users.info`), normalização de chaves Jira (`[A-Z][A-Z0-9]+-\d+`) e renderização.
4. **`itsm/views.py`:** Funções `montar_view_*` que retornam payloads para `views.open` / `views.update`. Não importam o Slack Bolt.
5. **`itsm/listeners.py`:** `registrar_listeners(app)` registra todos os `@app.command`, `@app.action`, `@app.view`, `@app.options`.

---

## 2. Esquema do Banco de Dados (`templates.db`)

* **`templates`:**
  * `id` (INTEGER PK)
  * `escopo` (TEXT NOT NULL): `'pessoal'` ou `'canal'`. *(Escopo global/universal foi removido propositalmente).*
  * `user_id` (TEXT NOT NULL): Preenchido quando `escopo == 'pessoal'`; string vazia `''` quando `escopo == 'canal'`.
  * `channel_id` (TEXT NOT NULL): Preenchido quando `escopo == 'canal'`; string vazia `''` quando `escopo == 'pessoal'`.
  * `slug` (TEXT NOT NULL): Nome de exibição e comando do template.
  * `categoria` (TEXT NOT NULL)
  * `corpo` (TEXT NOT NULL)
  * `usos` (INTEGER DEFAULT 0): Usado para ordenar os 4 botões de acesso rápido (`ORDER BY usos DESC`).
  * `tipo` (TEXT NOT NULL DEFAULT `'snippet'`): `'snippet'` (mensagem para copiar) ou `'lembrete'` (nota de processo, só leitura).
  * `demanda_id` (INTEGER, pode ser NULL): demanda à qual o item pertence. **Só itens de canal** são organizados por demanda; itens pessoais ficam sempre NULL.
* **`demandas`:** `id`, `channel_id` (TEXT NOT NULL), `parent_id` (NULL = nível 1, máximo 2 níveis, ex: Aprovações → GCT), `nome`, `ordem`.
* **`listas_opcoes`:** `nome` (TEXT PK), `opcoes_json` (TEXT JSON array).
* **`usuarios_inicializados`:** `user_id` (TEXT PK) — garante criação do template inicial apenas uma vez por usuário.

> **Regra de Migração:** Nunca use `NULL` em `user_id` ou `channel_id`; use sempre `''` para manter compatibilidade com bancos antigos que possuem restrição `NOT NULL`.

---

## 3. Fluxo de Contexto e Estado (`private_metadata`)

Cliques dentro de modais do Slack (`actions`, `options`, `view_submission`) **não enviam** o `channel_id` de origem no payload raiz.

* Todo modal carrega `ctx = {"channel_id": "...", "channel_name": "..."}` serializado em JSON dentro de `private_metadata`.
* Sempre extraia o contexto usando `_extrair_contexto_view(view)` ao transitar entre telas (`views.update`) ou responder ao `external_select`.
* A função `is_canal_compartilhado(channel_id, channel_name)` verifica se `channel_id` começa com `'C'` (canal público) ou `'G'` (canal privado/grupo) para habilitar a criação/exibição de templates de canal.

---

## 4. Restrições Críticas da API do Slack (Evite Erros `invalid_arguments`)

Ao editar qualquer bloco UI (`montar_view_*`), respeite rigorosamente os limites do Slack Block Kit:

1. **Atributo `value` de botões:** Nunca pode ser string vazia `""` (exige `len >= 1`). Use placeholders explícitos como `"busca"` ou `"novo"`.
2. **Título do Modal (`title.text`):** Máximo de **24 caracteres** (`[:24]`).
3. **Texto de opções (`plain_text` em `static_select` / `external_select`):** Máximo de **75 caracteres** (`[:75]`).
4. **Botões de Acesso Rápido:** Limitados a `limite=4` na query `buscar_top_templates`, usando `"style": "primary"` (verde) e `action_id` seguindo o padrão `btn_atalho_rapido_{idx}`.
5. **Single Socket Connection:** Apenas uma instância do script pode rodar por vez com o mesmo `SLACK_APP_TOKEN`.