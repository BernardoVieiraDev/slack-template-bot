# 02 - Reconhecer o projeto citado

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 29/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Identificar o projeto do Jira citado na mensagem e, se ele tiver um fluxo próprio, mudar a resposta.

## Como saber se está implementado

- [ ] O bot reconhece o projeto pela chave do card (ex.: GMUD-123) ou pelo nome
- [ ] Projetos com fluxo próprio geram resposta própria

## Evidência

Pista: no arquivo original, esta ideia estava abaixo da anotação "Acho que ja esta feito". O ITSM Assistant, que é outro bot, tem um reconhecimento assim em `itsm/fluxos.py` (`detectar_projeto`). Isso não prova que o bot do Help Jira tenha.

## Tópicos relacionados

- [03 - Pedir mensagens mais estruturadas](03%20-%20Pedir%20mensagens%20mais%20estruturadas.md)
- [22 - Automação das aprovações por projeto](22%20-%20Automacao%20das%20aprovacoes%20por%20projeto.md)

## Texto original

**Origem:** `features docs/Bot Features.md`

> ### 29/11/2026 — Bot do Help Jira: reconhecer de qual projeto a mensagem fala
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Avaliar mudar o algoritmo para identificar o projeto do Jira citado na mensagem. Algumas aprovações e cards seguem um fluxo próprio por projeto: se a mensagem citar um projeto que muda a resposta, o bot verifica se ela se encaixa num desses fluxos.

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
