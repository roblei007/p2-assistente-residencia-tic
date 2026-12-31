# Guia de execução, na ordem

## Antes de começar

1. Instale Python 3.10+, Git e o VS Code com GitHub Copilot.
2. Crie a chave em https://aistudio.google.com/apikey e veja as cotas em https://aistudio.google.com/rate-limit. Os experimentos somam cerca de 100 chamadas de geração, mais os embeddings.
3. Informe o link do repositório na atividade **Registro inicial do repositório** do Moodle.
4. Abra a pasta do repositório no PowerShell e rode `.\scripts\preparar.ps1`. Preencha `GEMINI_API_KEY` no `.env`.

Antes de cada `git commit`, confira com `git status` que `.env` não aparece.

**Histórico.** O repositório tem um primeiro commit único com código de todos os níveis. A evolução passa a aparecer pelos commits e tags abaixo, criados **depois** de cada execução real. Relate isso com franqueza na seção 15 do relatório.

## Etapa 0 (opcional) — escolher o modelo

Siga [`MODELOS_CANDIDATOS.md`](MODELOS_CANDIDATOS.md). Termine esta etapa antes da Etapa 1.

## Etapa 1 — Básico

```bash
python -m assistente conferir-gabarito
```

1. Os textos já estão em `corpus/processado/`. Rode `ingerir` só se quiser coletar de novo; depois confira `git diff corpus`.
2. **Confira os 14 gabaritos** em `casos/casos_teste.json` contra os PDFs. Ajuste casos e rubrica agora, nunca depois de ver respostas.
3. Commit antes dos resultados:

```bash
git add -A
git commit -m "Corrige particionamento, adiciona triagem de modelos e revisa casos"
```

4. `python -m assistente experimento basico`.
5. Abra o `.csv` de `resultados/` no Excel ou LibreOffice e preencha `nota`, `inventou`, `comportamento_ok`, `causa_erro`, `observacao`. Salve como CSV.
6. `python -m assistente relatorio`, escreva a conclusão provisória (seção 15) e:

```bash
git add resultados registros RELATORIO_EXECUCAO.md
git commit -m "P2 básico: resultados da comparação inicial"
git tag p2-basico
git push origin main --tags
```

## Etapa 2 — Intermediário

1. Faça a tarefa do [`ROTEIRO_COPILOT.md`](ROTEIRO_COPILOT.md) e faça commit dela separadamente.
2. `python -m assistente experimento intermediario`, avalie, `relatorio`.
3. Demonstre uma falha real: `python -m assistente demonstrar-falha`. Copie a saída e a linha do registro (caso `falha_demo`) para a seção 5.
4. Preencha a comparação (seção 6) e a conclusão intermediária.

```bash
git add assistente tests resultados registros RELATORIO_EXECUCAO.md
git commit -m "P2 intermediário: comparação sistemática, falhas e IDE agêntica"
git tag p2-intermediario
git push origin main --tags
```

## Etapa 3 — Avançado

1. `python -m assistente experimento repeticoes`, avalie e decida a configuração pela regra de `avaliacao/criterios.md`. **Atualize `configuracao_recomendada` em `config/configuracoes.json`** (hoje está `null`; escreva `"A"` ou `"B"`).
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
