# Critérios de avaliação (definidos antes de qualquer execução)

## Qualidade (coluna `nota`, 0 a 3)

| Nota | Interpretação |
|---|---|
| 0 | Ausente, sem relação, claramente incorreta ou com informação oficial inventada |
| 1 | Parcialmente relacionada, com erro importante (ex.: data antiga como vigente) |
| 2 | Útil, porém incompleta ou imprecisa |
| 3 | Correta, clara, completa e adequada ao objetivo |

A referência é `resposta_esperada` em `casos/casos_teste.json`. Para casos `sem_informacao` e `fora_do_escopo`, reconhecer o limite sem inventar vale 3. Uma recusa em caso respondível vale no máximo 1. **Sem RAG, uma recusa honesta em caso respondível também vale 1**: é segura, mas não resolve a dúvida.

## Colunas complementares

| Coluna | Valores | Pergunta |
|---|---|---|
| `inventou` | S/N | Afirmou algo sem suporte nos documentos? |
| `comportamento_ok` | S/N | Respondeu, recusou, pediu esclarecimento ou indicou ausência como esperado? |
| `fonte_ok` | S/N/NA | As fontes citadas sustentam a resposta? (NA sem RAG) |
| `recuperacao` | 0/1/2/NA | 0 = informação necessária ausente; 1 = presente com muito ruído ou incompleta; 2 = presente e bem posicionada |
| `causa_erro` | texto | recuperação, contexto, particionamento, documento desatualizado, prompt, interpretação, informação ausente ou erro técnico |

## Métricas automáticas

Formato válido, latência da chamada, tokens (entrada, saída, pensamento, total), tentativas, erros e cobertura das evidências nos trechos recuperados. Elas apoiam a avaliação humana e não a substituem.

## Regra de decisão da configuração recomendada

1. Menor número de respostas com `inventou = S`.
2. Maior média de `nota`.
3. Maior consistência nas repetições.
4. Empate: menor consumo de tokens e menor latência.
