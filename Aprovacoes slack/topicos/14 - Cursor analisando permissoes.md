# 14 - Cursor analisando permissões

| Campo | Valor |
|---|---|
| Status | A verificar |
| Projeto | Bot de aprovações do Slack |
| Ideia registrada em | 10/12/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Usar o Cursor no Slack com uma skill e um prompt padrão para ver se as permissões combinam com a descrição, respondendo na thread.

## Como saber se está implementado

- [ ] Existe a skill ou o prompt padrão
- [ ] O Cursor responde na thread com a análise
- [ ] O momento da análise foi definido

## Em aberto

- Onde fica a skill: repositório próprio ou pasta no repositório do app.
- Quando analisa: assim que o pedido chega ou só quando alguém pedir.

## Evidência

Nenhuma ainda. Este tópico não foi comparado com o código do projeto.

## Tópicos relacionados

- [02 - Matriz de criticidade e aprovação automática](02%20-%20Matriz%20de%20criticidade%20e%20aprovacao%20automatica.md)
- [06 - Descrição do usuário na mensagem](06%20-%20Descricao%20do%20usuario%20na%20mensagem.md)

## Texto original

**Origem:** `aprovacoes/bot_responder.md`

> App de aprovações
> • 10/12/2026 – Usar o Cursor no Slack (Cloud Agents) com uma skill que analisa se os escopos de uma solicitação fazem sentido com a descrição, respondendo na thread. Onde fica a skill (em aberto): num repositório próprio que funciona como skill ou numa pasta de skills dentro do repositório do app de aprovações, que o Cursor lê. Quando analisa (em aberto): automaticamente assim que a solicitação chega no canal, ou só quando alguém pede depois.

**Origem:** `aprovacoes/regra_automatica .md`

> E adicionar meus outros 3 pontos:
>
> - ver como o cursor pode agregar e fazer um prompt padrao

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
