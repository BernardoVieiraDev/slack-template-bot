# 01 - App de templates de mensagens

| Campo | Valor |
|---|---|
| Status | Parcial |
| Projeto | ITSM Assistant |
| Ideia registrada em | 27/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

App no Slack para cadastrar e reutilizar mensagens prontas, mais rápido do que escrever à mão (comando /t).

## Como saber se está implementado

- [x] Cadastro sem mexer no código, organizado por categoria ou demanda
- [x] Parâmetros manuais, de seleção e automáticos
- [ ] Parâmetros condicionais
- [x] Validação de campos obrigatórios, links e cards do Jira
- [x] Mensagem pronta exibida antes de copiar
- [x] Busca com autocompletar e botões dos mais usados
- [ ] Favoritos, recentes e valores padrão
- [ ] PostgreSQL e Docker (hoje usa SQLite)
- [ ] Futuro: integração com Jira, histórico e permissões

## Em aberto

- Decidir se os itens que faltam ainda interessam.

## Evidência

Conferido em 15/12/2026 por leitura do código (sem executar o bot). `itsm/motor.py` (variáveis e validação), `itsm/views.py` (`montar_view_busca_dinamica`, `montar_view_resultado_copia`), `itsm/db.py` (SQLite).

## Tópicos relacionados

- [02 - Notas de processo](02%20-%20Notas%20de%20processo.md)
- [03 - Snippets por tipo de demanda](03%20-%20Snippets%20por%20tipo%20de%20demanda.md)
- [04 - Três comandos separados](04%20-%20Tres%20comandos%20separados.md)
- [05 - Melhorar a interface](05%20-%20Melhorar%20a%20interface.md)

## Texto original

**Origem:** `features docs/Bot Features.md`

> Acho que ja esta feito:
>
>
> ### 27/11/2026 — ITSM Assistant: app de templates de mensagens no Slack
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> App em Python dentro do Slack para cadastrar e reutilizar mensagens prontas de ITSM, sem criar um bot para cada necessidade. Requisito principal: usar um template precisa ser mais rápido do que escrever a mensagem à mão.
>
> - Templates cadastrados sem mexer no código, organizados por processo ou finalidade.
> - Parâmetros manuais, de seleção, automáticos (saudação por horário, data) e condicionais.
> - Validação de campos obrigatórios e formatos (links, cards do Jira) e pré-visualização antes do envio.
> - Agilidade: busca, favoritos, recentes, autocompletar, valores padrão e botões.
> - Stack considerada: Python, Slack Bolt, PostgreSQL, Docker e Socket Mode (FastAPI opcional).
> - Futuro: integração com Jira, compartilhamento entre equipes, histórico e permissões.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: Parcial.
