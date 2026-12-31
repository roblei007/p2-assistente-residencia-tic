# Arquitetura

```mermaid
flowchart LR
  subgraph Ingestao
    D[PDFs e página oficial] --> X[extração e limpeza] --> P[trechos por cláusula] --> E[embeddings] --> I[(corpus/indice.json)]
  end
  Q[pergunta] --> V[preparar_pergunta] --> R{RAG?}
  R -- sim --> B[recuperar top_k] --> C[compor_prompt]
  R -- não --> C
  I --> B
  B -- nenhum trecho --> N[recusa padrão sem chamar o LLM]
  C --> L[chamar_llm] --> F[validar_resposta] --> S[resposta, fontes e registros]
```

| Módulo | Responsabilidade |
|---|---|
| `config.py` | carregar e validar a configuração |
| `ingestao.py`, `particionamento.py`, `indice.py` | corpus, trechos, índice e recuperação |
| `llm.py` | Gemini: parâmetros, timeout, tentativas, tokens |
| `provedores.py` | escolha do cliente; serviços compatíveis com OpenAI |
| `fluxo.py`, `validacao.py`, `registros.py` | etapas, validação e rastreabilidade |
| `experimentos.py`, `triagem.py`, `relatorio.py` | execuções, triagem e tabelas |

Cada execução permite ver separadamente: trechos recuperados e scores, prompt enviado, resposta bruta, fontes e configuração (arquivo `.jsonl` em `resultados/`).
