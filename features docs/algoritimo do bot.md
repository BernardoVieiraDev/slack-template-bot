# Contexto do Projeto
Este repositório contém um bot em fase beta que responde dúvidas sobre Jira em um canal do Slack. Ele funciona (ou irá operar) como um microsserviço.

Atualmente, a lógica de classificação funciona da seguinte forma:
- Possui um payload/estrutura contendo os tópicos, exemplos de palavras e exemplos de frases.
- Faz um pré-processamento básico na mensagem recebida (converte para minúsculas, remove acentuação e ignora saudações/stopwords como "bom dia", "boa tarde").
- Aplica um sistema simples de pontuação para decidir em qual tópico a mensagem se encaixa, contando também com um tópico de fallback para quando nenhum assunto é identificado.

**Os Dois Problemas Atuais:**
1. **Algoritmo frágil:** A contagem simples de palavras falha em cenários reais (palavras genéricas repetidas entre tópicos, erros de digitação rápidos no chat e perda de contexto entre palavras vizinhas).
2. **Payload mal estruturado e pouco representativo:** O arquivo atual de tópicos/exemplos está mal organizado e não reflete bem como os usuários realmente escrevem no canal. No entanto, **este diretório já contém o histórico real das mensagens do canal separadas por tópico**.

---

# Objetivo e Restrições
Precisamos resolver os dois problemas em conjunto — reestruturando o payload a partir das mensagens reais e evoluindo o motor de classificação — respeitando obrigatoriamente estas restrições:
1. **Sem IA Generativa (LLMs) em produção:** O microsserviço deve usar apenas algoritmos clássicos, estatísticos ou de NLP tradicional.
2. **Arquitetura de Microsserviço Enxuto:** A solução precisa ser leve (baixo consumo de RAM e CPU) e rápida (tempo de resposta na casa dos milissegundos), sem depender de modelos pesados em memória (como Transformers/PyTorch).
3. **Novo Payload Otimizado:** A partir das mensagens reais do canal separadas por tópico disponíveis no diretório, devemos gerar um **novo payload** em um formato otimizado especificamente para maximizar a acurácia do novo algoritmo.
4. **Validação Orientada a Dados (Teste de Acurácia):** O novo par *(algoritmo + novo payload)* deve ser validado contra o conjunto de mensagens reais de cada tópico (idealmente separando dados para treino/extração e dados para teste, evitando overfitting) para comprovar que o bot consegue classificar corretamente as mensagens reais nos seus respectivos tópicos.

---

# Sugestões de Abordagens (Referência)
Considere estas técnicas como ponto de partida ou combinação (mas fique livre para propor a arquitetura e o formato de payload que julgar mais eficientes para a nossa base de código):
- **TF-IDF + N-grams (bigramas) + Similaridade de Cosseno:** Para dar peso a termos específicos, capturar contexto de pares de palavras e gerar uma nota de confiança/threshold.
- **Fuzzy Matching (ex: RapidFuzz) e/ou Stemming:** Para lidar com erros de digitação comuns no Slack e variações morfológicas de palavras.
- **Classificação Clássica Leve (ex: Linear SVM, Regressão Logística ou Naive Bayes):** Caso faça sentido treinar diretamente em cima das mensagens históricas por tópico.
- **Lógica de Threshold / Desempate:** Para encaminhar casos ambíguos com segurança para o fallback ou confirmação.

---

# Sua Tarefa (Importante: Apenas Planejamento Primeiro)
1. **Analise o diretório completo:** Inspecione o código atual do bot, dependências instaladas, o payload antigo e **os arquivos com as mensagens reais do canal separadas por tópico**.
2. **Proponha a solução completa (Algoritmo + Novo Payload):**
   - Qual algoritmo/pipeline será usado no microsserviço e por quê (considerando precisão, RAM e tempo de resposta).
   - Qual será a nova estrutura/schema do payload e como as mensagens reais serão processadas para gerá-lo (extração de padrões, limpeza de ruído, separação de exemplos).
3. **Proponha a estratégia de validação/teste:** Como você vai testar se o novo algoritmo + novo payload acertam a classificação das mensagens reais de cada tópico (ex: matriz de confusão, taxa de acerto por tópico, casos que caem no fallback).
4. **Apresente um plano de implementação passo a passo** (arquivos a criar/alterar, scripts de geração do payload e suite de testes).

**NÃO escreva ou modifique código ainda.** Aguarde a minha aprovação do seu plano antes de iniciar a implementação.