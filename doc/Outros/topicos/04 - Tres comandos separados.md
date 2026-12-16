# 04 - Três comandos separados

| Campo | Valor |
|---|---|
| Status | Implementado |
| Projeto | ITSM Assistant |
| Ideia registrada em | 29/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Separar snippets, notas e fluxos em três telas, cada uma com seu comando.

## Como saber se está implementado

- [x] Comandos /t, /notas e /fluxos separados

## Em aberto

- As pessoas podem não decorar três comandos.
- Se os fluxos forem removidos (tópico 6), sobram dois comandos.

## Evidência

Conferido em 15/12/2026 por leitura do código (sem executar o bot). `itsm/config.py` e os três `@app.command` em `itsm/listeners.py`.

## Tópicos relacionados

- [02 - Notas de processo](02%20-%20Notas%20de%20processo.md)
- [06 - Fluxos automáticos e remoção pendente](06%20-%20Fluxos%20automaticos%20e%20remocao%20pendente.md)

## Texto original

**Origem:** `features docs/Bot Features.md`

> ### 29/11/2026 — ITSM Assistant: três funções em comandos separados
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Em vez de juntar tudo numa tela só, separar em três telas, cada uma com seu comando: snippets (já pronto), notas para lembrar quem usa o canal dos fluxos, e automação de fluxos que são só uma resposta. Ponto em aberto: as pessoas podem não decorar três comandos.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: Implementado.
