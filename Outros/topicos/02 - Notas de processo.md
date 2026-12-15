# 02 - Notas de processo

| Campo | Valor |
|---|---|
| Status | Implementado |
| Projeto | ITSM Assistant |
| Ideia registrada em | 29/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Notas para lembrar o que fazer em cada processo, separadas das mensagens para copiar (comando /notas).

## Como saber se está implementado

- [x] Existem dois tipos de item: snippet e nota
- [x] As notas têm tela própria e não poluem a tela de snippets

## Evidência

Conferido em 15/12/2026 por leitura do código (sem executar o bot). `comando_notas` em `itsm/listeners.py`, `montar_view_notas` e `montar_view_lembrete` em `itsm/views.py`.

## Tópicos relacionados

- [04 - Três comandos separados](04%20-%20Tres%20comandos%20separados.md)

## Texto original

**Origem:** `features docs/Bot Features.md`

> ### 29/11/2026 — ITSM Assistant: lembretes de processo, além dos snippets
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Nos snippets de um canal (por exemplo, Help Jira), alguns itens não são mensagens para copiar e colar, e sim notas para lembrar o que fazer, como o processo de aprovações. O app teria dois tipos: snippet e lembrete. Ponto em aberto: encaixar os lembretes sem deixar o design ainda mais confuso.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: Implementado.
