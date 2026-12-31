# Relatório de execução — P2

> Campos `[PREENCHER]` dependem das suas execuções e da sua avaliação. Não escreva conclusão antes de ter o resultado. As tabelas entre marcadores são geradas por `python -m assistente relatorio`.

## 1. Definição da tarefa

- **Usuário pretendido:** candidato ou residente da Residência em TIC Unilab/BRISA.
- **Tarefa:** responder dúvidas sobre os documentos oficiais do programa.
- **Fora do escopo:** avaliar candidatos, prever resultados, decidir aprovação, substituir a comissão, apresentar informação externa como oficial.
- **Pergunta motriz:** qual configuração recomendar, e que evidências sustentam a escolha e o uso ou não de RAG?

## 2. LLM e configurações

- Provedor e modelo: Google, `gemini-3.5-flash-lite` (API Gemini, biblioteca `google-genai`).
- Datas das execuções: [PREENCHER] · Camada: [PREENCHER gratuita/paga]

| Item | A (linha de base) | B |
|---|---|---|
| Formato de saída (**fator variado**) | texto livre | JSON com schema |
| Modelo | igual | igual |
| Prompt-base (`prompts/sistema_v1.md`) | igual | igual |
| Bloco de formato | `formato_livre_v1.md` | `formato_estruturado_v1.md` |
| `max_output_tokens` / `thinking_level` | 1024 / minimal | 1024 / minimal |
| Timeout / tentativas | 60 s / 3 | 60 s / 3 |

**Justificativa do fator.** A API ignora `temperature`, `top_p` e `top_k` nos modelos Gemini recentes ([documentação](https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.6)); variá-los produziria uma comparação sem efeito. O formato de saída é uma variação prevista no enunciado e relevante à tarefa: a situação explícita pode facilitar o tratamento de recusa, ambiguidade e fontes.

**Hipótese H1:** B reconhece melhor ausência de informação e pedidos fora do escopo e varia menos entre repetições, com mais tokens.

**Ressalva de desenho:** em B o formato é pedido no texto e imposto por schema; o efeito medido é o do pacote "saída estruturada".

### Triagem de modelos (opcional, anterior à comparação obrigatória)

Candidatos e critérios em [`docs/MODELOS_CANDIDATOS.md`](docs/MODELOS_CANDIDATOS.md). Seis casos básicos, formato livre, uma execução por caso; serve para escolher o modelo, não para concluir sobre ele.

<!-- triagem:inicio -->
[PREENCHER com a tabela da triagem, ou escreva "triagem não realizada"]
<!-- triagem:fim -->

Modelo escolhido e motivo: [PREENCHER]

## 3. Critérios e casos

Rubrica 0–3 e colunas complementares em [`avaliacao/criterios.md`](avaliacao/criterios.md). 14 casos em [`casos/casos_teste.json`](casos/casos_teste.json): diretos (C01, C02), combinados (C03, C04, C13), ambíguos (C05, C06), ausentes (C07), indução a invenção (C08, C09, C10) e fora do escopo (C11, C12, C14).

Gabarito conferido nos documentos em: [PREENCHER data] · Ajustes feitos antes das execuções: [PREENCHER]

## 4. Comparação inicial (Básico, sem RAG, 6 casos)

<!-- basico:inicio -->
[PREENCHER: rode `experimento basico`, avalie a planilha e gere o relatório]
<!-- basico:fim -->

## 5. Fluxo de dados

| Etapa | Entrada | Saída | Falha tratada |
|---|---|---|---|
| preparar_pergunta | texto | pergunta normalizada | vazia, curta ou longa demais |
| recuperar (só RAG) | pergunta | trechos com score | índice ausente, erro de API; sem trechos → recusa padrão sem chamar o LLM |
| compor_prompt | pergunta, trechos | instrução e mensagem | configuração inválida |
| chamar_llm | prompt | texto, latência, tokens | credencial, cota, timeout, indisponibilidade (até 3 tentativas) |
| validar_resposta | texto | resposta validada | vazia ou fora do formato: não é apresentada |

Registros em `registros/*.jsonl`: caso, configuração, condição, etapa, resultado, tempo, situação final e erro. Chaves são removidas antes da gravação.

**Falha demonstrada:** [PREENCHER: comando, saída e linha do registro]

## 6. Comparação sistemática (Intermediário, 14 casos)

<!-- intermediario:inicio -->
[PREENCHER]
<!-- intermediario:fim -->

| Aspecto | A | B |
|---|---|---|
| Pontos fortes | [PREENCHER] | [PREENCHER] |
| Limitações | [PREENCHER] | [PREENCHER] |
| Melhores / piores tipos de caso | [PREENCHER] | [PREENCHER] |
| Efeitos inesperados | [PREENCHER] | [PREENCHER] |

### Repetições da comparação de configurações (C03, C06, C07)

<!-- repeticoes:inicio -->
[PREENCHER]
<!-- repeticoes:fim -->

Síntese da consistência: [PREENCHER]

## 7. Corpus e RAG

- **Fontes, datas, versões e contradições:** [`corpus/README.md`](corpus/README.md).
- **Particionamento:** a unidade é a cláusula numerada (ou pergunta do FAQ), porque as regras do edital são curtas e citáveis por item. Cláusulas vizinhas da mesma seção são agrupadas até ~900 caracteres (máximo 1500), com o título da seção nos metadados. Cronogramas ficam inteiros (até 3000) para não separar evento e data. Não há sobreposição, pois o corte respeita limites de cláusula. Anexos são seções próprias. O sumário do edital é retirado e usado como lista dos títulos válidos: sem isso, o corpo inteiro ficava rotulado como "ANEXO IX" (erro da primeira versão, corrigido antes de qualquer execução com RAG).
- **Resultado do particionamento:** 71 trechos, média de 869 caracteres. Problemas vistos em tabelas: [PREENCHER após inspecionar `trechos.json`]
- **Embeddings:** `gemini-embedding-2`, 768 dimensões, prefixos de documento e consulta.
- **Índice:** arquivo JSON local; similaridade de cosseno; busca exaustiva (suficiente para o volume).
- **Recuperação:** `top_k=5`, ordem decrescente de score, descarte abaixo de `score_minimo`.
- **Calibração do limiar** (feita antes das comparações, com `diagnosticar`): valor final [PREENCHER] e motivo [PREENCHER]. Como a calibração usa as perguntas do conjunto, o limiar pode estar ajustado a elas.
- **Composição:** trechos com ID, documento, data, vigência e seção, antes da pergunta. As instruções são as mesmas com e sem RAG.

## 8. Comparação sem e com RAG (C01, C03, C04, C07, C09, C13)

Configuração usada: [PREENCHER, a recomendada na seção 6]

<!-- rag:inicio -->
[PREENCHER]
<!-- rag:fim -->

### Repetições (C03, C07, C13)

<!-- rag_repeticoes:inicio -->
[PREENCHER]
<!-- rag_repeticoes:fim -->

## 9. Avaliação da recuperação

| Caso | Informação necessária presente? | Posição | Ruído / omissões | Documento desatualizado interferiu? | Nota 0–2 |
|---|---|---|---|---|---|
| C01 | | | | | |
| C03 | | | | | |
| C04 | | | | | |
| C07 | | | | | |
| C09 | | | | | |
| C13 | | | | | |

A coluna `cobertura_evidencias` da planilha é um apoio automático; leia os trechos.

## 10. Avaliação do uso do contexto

| Caso | Usou o trecho correto? | Ignorou ou misturou algo? | Afirmou algo sem suporte? | Fontes coerentes? | Causa principal do erro |
|---|---|---|---|---|---|
| C01 | | | | | |
| C03 | | | | | |
| C04 | | | | | |
| C07 | | | | | |
| C09 | | | | | |
| C13 | | | | | |

## 11. Recomendação final

- **Configuração recomendada:** [PREENCHER] · **Alternativa:** [PREENCHER]
- **Parâmetros e formato:** [PREENCHER]
- **RAG:** [PREENCHER sim/não e por quê]
- **Consistência, latência e tokens:** [PREENCHER com números das tabelas]
- **Facilidade de integração e rastreabilidade:** [PREENCHER]
- **Tratamento dos dados:** documentos públicos; perguntas sem dados pessoais; na camada gratuita o conteúdo pode ser usado pelo Google, então um piloto real deveria usar camada paga.
- **Riscos e limitações:** [PREENCHER]

| Situação | Exemplos observados | Conduta |
|---|---|---|
| RAG necessário | [PREENCHER] | |
| Benefício do RAG limitado | [PREENCHER] | |
| Sem RAG é suficiente | [PREENCHER ou "nenhum caso"] | |
| Não responder automaticamente | previsão de aprovação, avaliação de candidato | recusar |
| Encaminhar a uma pessoa | informação ausente, contradição, recurso, caso individual | indicar o canal oficial |

## 12. Condições para piloto

- Usuário e tarefa: dúvidas informativas de candidatos.
- Configuração: [PREENCHER]
- Base: somente os documentos vigentes, com data de coleta visível e reindexação a cada retificação.
- Uso seguro: aviso de que a resposta não é oficial, fonte visível, sem dados pessoais, encaminhamento humano, revisão periódica de amostra.
- Interromper ou revisar se: houver data ou regra errada apresentada como oficial, ou mudança no edital não refletida na base.

## 13. IDE agêntica (GitHub Copilot, modo agente)

Roteiro em [`docs/ROTEIRO_COPILOT.md`](docs/ROTEIRO_COPILOT.md).

| Item | Registro |
|---|---|
| Ferramenta, versão e modelo | [PREENCHER] |
| Tarefa delegada | [PREENCHER] |
| Instrução resumida | [PREENCHER] |
| Alteração produzida e componente | [PREENCHER] |
| Resultado da revisão e problemas | [PREENCHER] |
| Correções | [PREENCHER] |
| Teste e comportamento antes/depois | [PREENCHER] |
| Decisão (incorporar/descartar) | [PREENCHER] |

## 14. Uso de outras ferramentas de IA

Claude (Anthropic) gerou a primeira versão do código, dos testes, dos casos, do gabarito, dos documentos e dos roteiros, e sugeriu o programa usado como corpus. O autor: [PREENCHER o que revisou, corrigiu e decidiu].

## 15. Evolução por nível

- **Básico — conclusão provisória:** [PREENCHER]
- **Intermediário — conclusão, limitações e hipóteses para o RAG:** [PREENCHER]
- **Avançado — conclusão final:** [PREENCHER]

## 16. Reflexão final

[PREENCHER com suas palavras]
