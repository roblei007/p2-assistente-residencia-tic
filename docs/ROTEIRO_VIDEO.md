# Roteiro do vídeo (meta: 6 min 30; limite: 7 min)

Grave a tela com narração, fonte grande no terminal, `.env` fechado. Publique como **não listado** e revise as legendas automáticas.

| Tempo | Tela | O que dizer |
|---|---|---|
| 0:00–0:50 | README | "Este assistente responde dúvidas sobre a Residência em TIC Unilab/BRISA. Não avalia candidatos nem prevê resultado. Uso o gemini-3.5-flash-lite e comparo saída livre (A) com saída estruturada (B). Não variei temperatura porque o modelo ignora esse parâmetro." |
| 0:50–1:50 | `perguntar "Quando é a prova?" --config A`, depois `--config B` | Diga qual configuração está ativa e o que muda na resposta. |
| 1:50–2:50 | Tabelas das seções 6 e 8 | Cite os **seus** números de qualidade, latência e tokens, inclusive onde a preferida foi pior. |
| 2:50–4:30 | `perguntar "Quantos candidatos são chamados para a prova presencial?" --config B`, depois com `--rag` | Mostre os trechos recuperados, os scores, a data da alteração e as fontes. |
| 4:30–5:20 | Um caso real de falha da planilha e a falha de API (`demonstrar-falha`) com o registro | Explique a causa e como o fluxo encerrou. |
| 5:20–6:30 | Recomendação e diff do Copilot | Configuração, uso do RAG, condições do piloto, o que o Copilot fez e o que você corrigiu. |

Ajuste o roteiro aos resultados reais. Se o comportamento esperado não aparecer, mostre o que apareceu.
