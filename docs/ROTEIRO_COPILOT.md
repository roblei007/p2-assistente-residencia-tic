# Tarefa delegada ao GitHub Copilot (modo agente)

**Tarefa real e delimitada:** hoje o programa aceita qualquer texto no campo `fontes`. Uma fonte inventada passa sem aviso. Implementar essa checagem.

## Antes

1. Commit limpo e `python -m pytest -q` verde.
2. Rode um exemplo com a configuração B e guarde a saída.

## Instrução (cole no Copilot, modo Agent)

> Em assistente/validacao.py, crie a função conferir_fontes(fontes, trechos) que separa os identificadores citados em válidos (presentes nos ids dos trechos recuperados) e inválidos. Em assistente/fluxo.py, na etapa validar_resposta, use a função: mantenha em r["fontes"] só as válidas, guarde as inválidas em r["fontes_invalidas"] e registre a quantidade no log da etapa. Sem RAG, trechos é None e qualquer fonte citada é inválida. Crie testes em tests/test_fontes.py cobrindo: todas válidas, uma inventada, sem RAG e identificador entre colchetes. Não altere prompts, configurações, casos nem outros arquivos e não adicione dependências.

## Revisão (não aceite sem passar por tudo)

- [ ] Li o diff inteiro e sei explicar cada linha.
- [ ] Só `validacao.py`, `fluxo.py` e o teste novo mudaram (`git diff --stat`).
- [ ] Nenhuma dependência nova.
- [ ] `[EDITAL-003]` e `EDITAL-003` são tratados igualmente; `fontes` com item que não é texto não quebra.
- [ ] Os testes falham se a função for quebrada de propósito.
- [ ] `python -m pytest -q` passa e o exemplo de antes foi comparado com o de depois.

## Depois

Registre na seção 13 do relatório, inclusive o que o Copilot errou. Faça o commit separado: `git commit -m "Valida fontes citadas (com apoio do Copilot, revisado)"`.

A alteração não muda o prompt nem a resposta, só a checagem das fontes. Se for incorporada depois de alguma execução, registre isso no relatório.
