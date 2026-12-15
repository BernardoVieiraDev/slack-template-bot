# 03 - Snippets por tipo de demanda

| Campo | Valor |
|---|---|
| Status | Implementado |
| Projeto | ITSM Assistant |
| Ideia registrada em | 29/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Organizar os snippets do canal por tipo e subtipo, como Aprovações → GCT.

## Como saber se está implementado

- [x] Tipos e subtipos por canal
- [x] Navegação por demanda

## Evidência

Conferido em 15/12/2026 por leitura do código (sem executar o bot). Tabela `demandas` em `itsm/db.py` (até 2 níveis) e `montar_view_demanda` em `itsm/views.py`.

## Tópicos relacionados

- [01 - App de templates de mensagens](01%20-%20App%20de%20templates%20de%20mensagens.md)

## Texto original

**Origem:** `features docs/Bot Features.md`

> ### 29/11/2026 — ITSM Assistant: snippets do canal organizados por tipo de demanda
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Um canal como o Help Jira recebe vários tipos de demanda, cada um com respostas diferentes. Separar os snippets por tipo e subtipo para a pessoa ir selecionando: por exemplo, Aprovações → GCT, banco de dados etc.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: Implementado.
