# Guia de execução, na ordem

## Antes de começar

1. Instale Python 3.10+, Git e o VS Code com GitHub Copilot.
2. Crie a chave em https://aistudio.google.com/apikey e veja em https://aistudio.google.com/rate-limit as cotas de `gemini-3.5-flash-lite` e `gemini-embedding-2`. Os experimentos somam cerca de 90 chamadas de geração, mais os embeddings.
3. Crie no GitHub o repositório **público** `p2-assistente-residencia-tic`, vazio, e informe o link na atividade **Registro inicial do repositório** do Moodle.
4. Extraia o zip, abra a pasta e siga a instalação do `README.md`. Rode `python -m pytest -q`.
5. `git init -b main` e `git remote add origin <URL do seu repositório>`.

Antes de cada `git commit`, confira com `git status` que `.env` não aparece.

## Etapa 1 — Básico

```bash
python -m assistente ingerir
python -m assistente conferir-gabarito
```

1. Se `ingerir` falhar em alguma fonte, salve o documento em `corpus/brutos/` com o nome indicado e rode de novo.
2. Abra `corpus/processado/*.txt` e **confira os 13 gabaritos** em `casos/casos_teste.json` contra os PDFs. Eles foram escritos a partir de uma leitura automática e podem ter erro. Para C07 e C08, procure no texto para confirmar que a informação não existe.
3. Anote a data da coleta em `corpus/README.md`. Ajuste casos e rubrica **agora**, nunca depois de ver respostas.
4. Primeiro commit, ainda sem resultados:

```bash
git add .gitignore .env.example requirements.txt README.md RELATORIO_EXECUCAO.md config prompts casos avaliacao docs
git add assistente/__init__.py assistente/__main__.py assistente/config.py assistente/registros.py assistente/llm.py assistente/validacao.py assistente/fluxo.py assistente/experimentos.py assistente/relatorio.py assistente/ingestao.py
git add corpus/fontes.json corpus/README.md corpus/processado/*.txt
git commit -m "P2 básico: integração, linha de base, casos e critérios"
```

5. Rode `python -m assistente experimento basico`.
6. Abra o `.csv` de `resultados/` no Excel ou LibreOffice e preencha `nota`, `inventou`, `comportamento_ok`, `causa_erro`, `observacao` (e `fonte_ok`, `recuperacao` quando houver RAG). Salve como CSV.
7. `python -m assistente relatorio`, escreva a conclusão provisória (seção 15) e:

```bash
git add resultados registros RELATORIO_EXECUCAO.md
git commit -m "P2 básico: resultados da comparação inicial"
git tag p2-basico && git push -u origin main --tags
```

## Etapa 2 — Intermediário

1. Faça a tarefa do [`ROTEIRO_COPILOT.md`](ROTEIRO_COPILOT.md) e faça commit dela separadamente.
2. `python -m assistente experimento intermediario`, avalie, `relatorio`.
3. Demonstre uma falha real. No terminal, `GEMINI_API_KEY=invalida python -m assistente perguntar "Qual o valor da bolsa?"` (PowerShell: `$env:GEMINI_API_KEY="invalida"` antes do comando e `Remove-Item Env:GEMINI_API_KEY` depois). Copie a saída e a linha do registro para a seção 5.
4. Preencha a comparação (seção 6) e a conclusão intermediária.

```bash
git add tests/conftest.py tests/test_fluxo.py assistente resultados registros RELATORIO_EXECUCAO.md
git reset assistente/particionamento.py assistente/indice.py
git commit -m "P2 intermediário: comparação sistemática, falhas e IDE agêntica"
git tag p2-intermediario && git push --tags origin main
```

## Etapa 3 — Avançado

1. `python -m assistente experimento repeticoes`, avalie e decida a configuração pela regra de `avaliacao/criterios.md`. **Atualize `configuracao_recomendada` em `config/configuracoes.json`** (o valor `B` é provisório).
2. `python -m assistente indexar` e inspecione `corpus/processado/trechos.json`: o cronograma ficou inteiro? As cláusulas foram cortadas no lugar certo?
3. `python -m assistente diagnosticar`: compare os scores de casos respondíveis e não respondíveis, ajuste `score_minimo` e anote o motivo. Depois não mexa mais.
4. `python -m assistente experimento rag` e `python -m assistente experimento rag_repeticoes`.
5. Avalie as planilhas, rode `relatorio` e preencha as seções 7 a 16 e o `README.md`.

```bash
git add assistente tests corpus config resultados registros README.md RELATORIO_EXECUCAO.md
git commit -m "P2 avançado: RAG, comparação sem e com recuperação e recomendação"
git tag p2-avancado && git push --tags origin main
```

Depois de gravar o vídeo, coloque o link no README, faça commit e envie. Se a tag final precisar incluir o link: `git tag -f p2-avancado && git push -f origin p2-avancado`.

## Problemas comuns

| Sintoma | O que fazer |
|---|---|
| `limite_de_cota` | Espere a cota renovar e use o comando `--continuar` que o programa mostra |
| `credencial_invalida` | Confira o `.env` |
| `requisicao_invalida` | Confira o nome do modelo no AI Studio e em `config/configuracoes.json` |
| Muitas recusas com RAG | `score_minimo` alto: rode `diagnosticar` |
