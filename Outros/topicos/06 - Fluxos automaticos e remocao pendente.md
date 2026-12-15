# 06 - Fluxos automáticos e remoção pendente

| Campo | Valor |
|---|---|
| Status | Parcial |
| Projeto | ITSM Assistant |
| Ideia registrada em | 29/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

A automação de respostas de uma mensagem só foi feita (/fluxos). Uma nota sem data, no topo do arquivo, pede para tirá-la, porque o template já resolve.

## Como saber se está implementado

- [x] Fluxos respondem ou sugerem um snippet ao reconhecer a mensagem
- [ ] Decisão atual: remover o comando /fluxos e o código relacionado

## Em aberto

- Confirmar a remoção antes de apagar o código.

## Evidência

Conferido em 15/12/2026 por leitura do código (sem executar o bot). A funcionalidade existe em `itsm/fluxos.py`, `comando_fluxos` e `ao_receber_mensagem` (`itsm/listeners.py`). A remoção ainda não foi feita.

## Tópicos relacionados

- [04 - Três comandos separados](04%20-%20Tres%20comandos%20separados.md)

## Texto original

**Origem:** `features docs/Bot Features.md`

> ### 29/11/2026 — ITSM Assistant: automatizar fluxos de uma resposta só, como o primeiro acesso ao XWiki
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Alguns fluxos se resolvem com uma única mensagem e dão para automatizar. Exemplo: no primeiro acesso ao XWiki, a resposta é sempre a mesma mensagem.

**Origem:** `features docs/Bot Features.md`

> Tirar a questão de fluxo pq se é so uma mensagem o template resolve e fica uma funcionalidade muita preguiçosa

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: Parcial.
