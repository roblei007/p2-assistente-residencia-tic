# P2 — Recomendação fundamentada de configuração

Assistente de terminal que responde dúvidas sobre a **Residência em TIC (Unilab, IEDS e BRISA)** e estudo comparativo para recomendar como configurar o LLM.

**Autor:** Roberto Alves Leite · TrendsIA — Formação em Agentes de Inteligência Artificial

- Relatório: [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md)
- Vídeo (até 7 min): [PREENCHER link do YouTube não listado]

## Domínio, tarefa e limites

Responder perguntas de candidatos sobre requisitos, documentos, etapas, prazos, bolsa e responsabilidades, com base no edital e documentos complementares. O assistente **não** avalia candidatos, não prevê resultados, não decide aprovação e não substitui a comissão.

## LLM e configurações

Google Gemini, modelo `gemini-3.5-flash-lite`, embeddings `gemini-embedding-2`.

| Config. | Formato de saída | Demais condições |
|---|---|---|
| A (linha de base) | Texto livre | Mesmo modelo, prompt-base, casos, `max_output_tokens=1024`, `thinking_level=minimal` |
| B | JSON com schema (`situacao`, `resposta`, `fontes`, `ressalvas`) | idem |

A configuração recomendada começa vazia (`null`) em `config/configuracoes.json` e é definida depois dos resultados. A escolha do modelo pode passar por uma triagem opcional: [`docs/MODELOS_CANDIDATOS.md`](docs/MODELOS_CANDIDATOS.md).

Temperatura e `top_p` não foram variados porque a documentação do Gemini informa que [esses parâmetros são ignorados neste modelo](https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.6).

## Corpus

Edital, alteração de 22/12/2026 e página oficial (FAQ e cronograma). Detalhes em [`corpus/README.md`](corpus/README.md).

## Arquitetura

```
pergunta → preparar_pergunta → [recuperar] → compor_prompt → chamar_llm → validar_resposta → resposta + registros
ingestão: documentos → texto → trechos por cláusula → embeddings → corpus/indice.json
```

## Instalação e configuração

Requer Python 3.10 ou superior.

```bash
python -m venv .venv                 # ou, no Windows: .\scripts\preparar.ps1
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env             # preencha GEMINI_API_KEY
```

## Execução

```bash
python -m assistente ingerir                      # baixa os documentos
python -m assistente conferir-gabarito
python -m assistente experimento basico           # linha de base (A) e configuração B
python -m assistente experimento intermediario    # 14 casos, A e B
python -m assistente experimento repeticoes       # 3 casos x 3 repetições, A e B
python -m assistente indexar                      # particiona e gera o índice
python -m assistente experimento rag              # sem e com RAG
python -m assistente experimento rag_repeticoes
python -m assistente relatorio                    # atualiza as tabelas
python -m assistente demonstrar-falha             # chave inválida, encerramento controlado
python -m assistente modelos                      # candidatos da triagem (opcional)
python -m assistente triagem --modelos g35-flash-lite,g-helium
python -m assistente perguntar "Qual o valor da bolsa?" --config B --rag
python -m pytest -q                               # testes (não usam a API)
```

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `assistente/` | código-fonte |
| `config/`, `prompts/` | configurações e versões dos prompts |
| `casos/`, `avaliacao/` | casos de teste e rubrica |
| `corpus/` | fontes, texto extraído, trechos e índice |
| `resultados/`, `registros/` | planilhas, detalhes (JSONL) e registros das etapas |
| `docs/` | guia, arquitetura, modelos candidatos e roteiros |
| `scripts/` | preparação do ambiente (Windows e Linux/macOS) |
| `tests/` | testes automatizados |

## Limitações

- Corpus pequeno, de um único programa, sujeito a novas alterações.
- Camada gratuita do Gemini: o conteúdo enviado pode ser usado pelo Google ([termos](https://ai.google.dev/gemini-api/terms)). Não digite dados pessoais.
- Extração de tabelas de PDF pode perder a estrutura.
- Avaliação humana feita por uma única pessoa.
- O assistente não sabe a data de hoje: pode falar de um prazo já vencido como se fosse futuro.
- [PREENCHER limitações observadas nos testes]
