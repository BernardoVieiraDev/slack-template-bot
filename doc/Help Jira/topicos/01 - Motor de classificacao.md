# 01 - Motor de classificação

| Campo | Valor |
|---|---|
| Status | Parcial |
| Projeto | Bot do Help Jira |
| Ideia registrada em | 27/11/2026 |
| Última atualização | 15/12/2026 |

## Resumo

Chegar a 100% de acerto com ajuda de LLM. Talvez sugerir um tópico a mais (hoje são 3) e talvez ainda ajustar o algoritmo. Hoje: 72% sem LLM e 91% contando os 3 tópicos sugeridos.

A meta antiga, de 90% sem LLM, foi descartada.

## Como saber se está implementado

- [ ] A LLM participa da classificação
- [ ] O acerto medido chegou a 100%
- [ ] Foi decidido se o bot passa a sugerir 4 tópicos em vez de 3
- [ ] Foi decidido se o algoritmo ainda será ajustado

## Em aberto

- Talvez: sugerir 4 tópicos em vez de 3.
- Talvez: ajustar o algoritmo (as técnicas estão no texto original).
- Definir se os 100% valem para o primeiro palpite ou contam os tópicos sugeridos.
- Definir quando a LLM entra: em toda mensagem ou só nos casos de dúvida (ver tópico 17).

## Evidência

Números informados pelo dono do projeto em 15/12/2026: 72% de acerto sem LLM e 91% com os 3 tópicos sugeridos. Ainda não conferido no código.

## Tópicos relacionados

- [04 - Sugerir 2 ou 3 tópicos quando errar](04%20-%20Sugerir%202%20ou%203%20topicos%20quando%20errar.md)
- [06 - Auto-melhoria com mensagens não identificadas](06%20-%20Auto-melhoria%20com%20mensagens%20nao%20identificadas.md)
- [17 - Uso restrito de LLM](17%20-%20Uso%20restrito%20de%20LLM.md)

## Texto original

**Origem:** `help-jira/help-jira.md` (trecho idêntico em `features docs/bot-help-features.md`)

> ### 27/11/2026 — Bot de suporte Jira no Slack: melhorar a classificação de tópicos
>
> **Projeto:** Automatização de processos ITSM (longo prazo)
>
> Evoluir o bot beta para um microsserviço leve (< 10 ms, ~40–80 MB de RAM), sem IA generativa. Hoje ele limpa o texto e soma pontos por palavras contra um JSON de tópicos; falha com palavras genéricas, erros de digitação e frases que dependem do contexto.
>
> - Dúvida central: como ganhar precisão usando o JSON de exemplos atual, sem LLM.
> - Caminho recomendado: TF-IDF + bigramas + similaridade de cosseno como motor; stemming + RapidFuzz contra erros de digitação; nota de corte com botões no Slack nos casos ambíguos (os cliques viram novos exemplos).
> - Para depois: classificador supervisionado (SVM ou Naive Bayes) quando houver histórico rotulado.
> - Descartado: embeddings locais, por exigirem 600 MB a 1,5 GB de RAM.

**Origem:** `features docs/algoritimo do bot.md`

> # Contexto do Projeto
> Este repositório contém um bot em fase beta que responde dúvidas sobre Jira em um canal do Slack. Ele funciona (ou irá operar) como um microsserviço.
>
> Atualmente, a lógica de classificação funciona da seguinte forma:
> - Possui um payload/estrutura contendo os tópicos, exemplos de palavras e exemplos de frases.
> - Faz um pré-processamento básico na mensagem recebida (converte para minúsculas, remove acentuação e ignora saudações/stopwords como "bom dia", "boa tarde").
> - Aplica um sistema simples de pontuação para decidir em qual tópico a mensagem se encaixa, contando também com um tópico de fallback para quando nenhum assunto é identificado.
>
> **Os Dois Problemas Atuais:**
> 1. **Algoritmo frágil:** A contagem simples de palavras falha em cenários reais (palavras genéricas repetidas entre tópicos, erros de digitação rápidos no chat e perda de contexto entre palavras vizinhas).
> 2. **Payload mal estruturado e pouco representativo:** O arquivo atual de tópicos/exemplos está mal organizado e não reflete bem como os usuários realmente escrevem no canal. No entanto, **este diretório já contém o histórico real das mensagens do canal separadas por tópico**.
>
> ---
>
> # Objetivo e Restrições
> Precisamos resolver os dois problemas em conjunto — reestruturando o payload a partir das mensagens reais e evoluindo o motor de classificação — respeitando obrigatoriamente estas restrições:
> 1. **Sem IA Generativa (LLMs) em produção:** O microsserviço deve usar apenas algoritmos clássicos, estatísticos ou de NLP tradicional.
> 2. **Arquitetura de Microsserviço Enxuto:** A solução precisa ser leve (baixo consumo de RAM e CPU) e rápida (tempo de resposta na casa dos milissegundos), sem depender de modelos pesados em memória (como Transformers/PyTorch).
> 3. **Novo Payload Otimizado:** A partir das mensagens reais do canal separadas por tópico disponíveis no diretório, devemos gerar um **novo payload** em um formato otimizado especificamente para maximizar a acurácia do novo algoritmo.
> 4. **Validação Orientada a Dados (Teste de Acurácia):** O novo par *(algoritmo + novo payload)* deve ser validado contra o conjunto de mensagens reais de cada tópico (idealmente separando dados para treino/extração e dados para teste, evitando overfitting) para comprovar que o bot consegue classificar corretamente as mensagens reais nos seus respectivos tópicos.
>
> ---
>
> # Sugestões de Abordagens (Referência)
> Considere estas técnicas como ponto de partida ou combinação (mas fique livre para propor a arquitetura e o formato de payload que julgar mais eficientes para a nossa base de código):
> - **TF-IDF + N-grams (bigramas) + Similaridade de Cosseno:** Para dar peso a termos específicos, capturar contexto de pares de palavras e gerar uma nota de confiança/threshold.
> - **Fuzzy Matching (ex: RapidFuzz) e/ou Stemming:** Para lidar com erros de digitação comuns no Slack e variações morfológicas de palavras.
> - **Classificação Clássica Leve (ex: Linear SVM, Regressão Logística ou Naive Bayes):** Caso faça sentido treinar diretamente em cima das mensagens históricas por tópico.
> - **Lógica de Threshold / Desempate:** Para encaminhar casos ambíguos com segurança para o fallback ou confirmação.
>
> ---
>
> # Sua Tarefa (Importante: Apenas Planejamento Primeiro)
> 1. **Analise o diretório completo:** Inspecione o código atual do bot, dependências instaladas, o payload antigo e **os arquivos com as mensagens reais do canal separadas por tópico**.
> 2. **Proponha a solução completa (Algoritmo + Novo Payload):**
>    - Qual algoritmo/pipeline será usado no microsserviço e por quê (considerando precisão, RAM e tempo de resposta).
>    - Qual será a nova estrutura/schema do payload e como as mensagens reais serão processadas para gerá-lo (extração de padrões, limpeza de ruído, separação de exemplos).
> 3. **Proponha a estratégia de validação/teste:** Como você vai testar se o novo algoritmo + novo payload acertam a classificação das mensagens reais de cada tópico (ex: matriz de confusão, taxa de acerto por tópico, casos que caem no fallback).
> 4. **Apresente um plano de implementação passo a passo** (arquivos a criar/alterar, scripts de geração do payload e suite de testes).
>
> **NÃO escreva ou modifique código ainda.** Aguarde a minha aprovação do seu plano antes de iniciar a implementação.

**Origem:** `help-jira/melhorias..md`

> - Tentar chegar em 90% de acerto sem LLM e se nao conseguir tentar com mesmo

## Histórico

- 15/12/2026: tópico criado a partir das notas originais. Status: A verificar.
- 15/12/2026: meta trocada de 90% sem LLM para 100% com LLM. A restrição "sem LLM em produção" do texto original deixou de valer. Status: Parcial.
