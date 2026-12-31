# Modelos candidatos (consulta em 30/12/2026)

O P2 exige comparar duas configurações de **um mesmo** modelo e não pede comparação entre modelos. A triagem abaixo é opcional e serve só para escolher esse modelo. Confira preços, cotas e IDs no provedor antes de usar: eles mudam com frequência.

## Candidatos

| ID no projeto | Modelo | Preço por 1M tokens (entrada / saída) | Camada gratuita | Por que avaliar | Cuidado |
|---|---|---|---|---|---|
| `g35-flash-lite` | gemini-3.5-flash-lite | US$ 0,30 / 2,50 | sim | Escolha atual; barato e sem data de desligamento anunciada | Ignora `temperature` e `top_p` |
| `g31-flash-lite` | gemini-3.1-flash-lite | US$ 0,25 / 1,50 | sim | Mais barato | Desligamento a partir de 07/05/2027 |
| `g-helium` | gemini-helium | US$ 1,50 / 7,50 | sim | Lançado em 18/12/2026; aceita `thinking_level` minimal | Cerca de 3 a 5 vezes o preço do 3.5 Flash-Lite |
| `g38-flash` | gemini-3.8-flash | US$ 0,75 / 3,75 até 31/12; 1,50 / 7,50 a partir de 01/01/2027 | sim | Meio-termo | Não tem `minimal`; usa `low` |
| `sabiazinho-4` | Sabiazinho-4 (Maritaca) | R$ 1,00 / 4,00 | não considerada | Especializado em português do Brasil | Pago; formato JSON só pela instrução |
| `groq-gpt-oss-20b` | openai/gpt-oss-20b (Groq) | — | sim, com cota apertada | Modelo aberto | Limite de tokens por minuto pode travar o RAG |
| `local-gemma4` | gemma4:e4b (Ollama) | sem cobrança | local | Perguntas não saem do computador | Latência depende do seu hardware |
| `local-qwen35` | qwen3.5:9b (Ollama) | sem cobrança | local | Alternativa local | Exige mais memória |

Fontes: [preços Gemini](https://aistudio.google.com/docs/pricing), [desligamentos Gemini](https://ai.google.dev/gemini-api/docs/deprecations), [preços Maritaca](https://www.maritaca.ai/en/pricing), [limites Groq](https://console.groq.com/docs/rate-limits), [biblioteca Ollama](https://registry.ollama.ai/library).

Se o curso disponibilizar o LLM institucional com API compatível com a da OpenAI, acrescente-o em `config/modelos_candidatos.json` como `openai_compativel`.

## Ordem sugerida

1. **Primeira rodada (só a chave do Gemini):** `g35-flash-lite`, `g31-flash-lite`, `g-helium`.
2. **Se quiser um modelo brasileiro:** `sabiazinho-4`.
3. **Se privacidade pesar:** um local. Rode `ollama list` e baixe com `ollama pull gemma4:e4b` se faltar.

```bash
python -m assistente modelos
python -m assistente triagem                                  # os três ativos, sem RAG
python -m assistente indexar                                  # uma vez
python -m assistente triagem --rag                            # mesmos trechos para todos
python -m assistente triagem --modelos sabiazinho-4,local-gemma4
```

## Como decidir (definido antes de rodar)

Avalie as colunas manuais da planilha com [`avaliacao/criterios.md`](../avaliacao/criterios.md). Elimine quem inventar informação oficial; depois compare nota média, comportamento esperado, latência, tokens, custo e tratamento dos dados. O limiar `score_minimo` e a recuperação ficam iguais para todos.

## Para adotar outro modelo

Edite `config/configuracoes.json`: `provedor`, `modelo`, e, se não for Gemini, `base_url`, `chave_env` e `modo_json`. Os embeddings continuam no Gemini. Depois **refaça todos os experimentos** com o modelo adotado e atualize README e relatório.

Num modelo que respeite `temperature`, é possível acrescentar `"temperatura"` em `parametros_comuns` e estudar o efeito como complemento; o cliente Gemini deste projeto não envia esse parâmetro.
