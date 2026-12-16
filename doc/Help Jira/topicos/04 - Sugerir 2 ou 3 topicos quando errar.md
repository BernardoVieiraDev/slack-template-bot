# 04 - Sugerir 2 ou 3 tópicos quando errar

| Campo | Valor |
|---|---|
| Status | Implementado |
| Projeto | Bot do Help Jira |
| Ideia registrada em | Sem data (arquivo salvo em 15/12/2026) |
| Última atualização | 15/12/2026 |

## Resumo

Quando há dúvida ou erro, o bot sugere 3 tópicos para a pessoa escolher. Com isso, o acerto vai de 72% para 91%.

## Como saber se está implementado

- [x] O bot sugere 3 tópicos para escolher
- [x] Existe medição do acerto com as sugestões (91%)

## Evidência

Confirmado pelo dono do projeto em 15/12/2026. Falta anotar o arquivo e a função no código.

## Tópicos relacionados

- [01 - Motor de classificação](01%20-%20Motor%20de%20classificacao.md)
- [06 - Auto-melhoria com mensagens não identificadas](06%20-%20Auto-melhoria%20com%20mensagens%20nao%20identificadas.md)

## Texto original

**Origem:** `help-jira/melhorias..md`

> - Adicionar funcionalidade/ Lógica de caso o usuário fale que esse é o caso errado ele sugere 2 ou 3 pares próximos para escolher sobre o que se trata (e com essa mecanica chegar em 100% com ele sempre sugerindo o tópico certo entre um dos 2 ou 3) vou ter que pensarnem como fazer essa Lógica para sempre vir os certos se eu crio um sistema de primos entre os tópicos ou so realmente coloco as outras duas opções mais provaveis

**Origem:** `help-jira/help-jira.md` (trecho idêntico em `features docs/bot-help-features.md`)

> - Caminho recomendado: TF-IDF + bigramas + similaridade de cosseno como motor; stemming + RapidFuzz contra erros de digitação; nota de corte com botões no Slack nos casos ambíguos (os cliques viram novos exemplos).

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
- 15/12/2026: marcado como Implementado pelo dono do projeto. Aprender com as escolhas saiu dos itens, porque a auto-melhoria (tópico 6) foi descartada. A ideia de sugerir um tópico a mais está no tópico 1.
