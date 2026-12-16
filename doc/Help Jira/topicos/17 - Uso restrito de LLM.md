# 17 - Uso restrito de LLM

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 09/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

A LLM não lê tudo por padrão: só entra automaticamente em tipos específicos de pedido.

## Como saber se está implementado

- [ ] A LLM só é chamada nos tipos de pedido definidos
- [ ] A lista desses tipos está configurada ou documentada

## Em aberto

- A LLM responde em texto livre ou escolhe entre opções.
- Como conciliar o uso restrito com a meta de 100% com LLM do tópico 1: a LLM entra em toda mensagem ou só nos casos de dúvida.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [01 - Motor de classificação](01%20-%20Motor%20de%20classificacao.md)
- [18 - MVP pessoal com Ollama](18%20-%20MVP%20pessoal%20com%20Ollama.md)

## Texto original

**Origem:** `help-jira/help-jira.md`

> • 09/12/2026 – LLM não ler tudo por padrão: só ser usada automaticamente em tipos específicos de solicitação. Em aberto: a LLM responde em texto livre ou escolhe entre opções.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
- 15/12/2026: o uso de LLM em produção foi aceito (ver tópico 1). O teste com Ollama (tópico 18) foi descartado.
