# Corpus

Três fontes públicas do programa Residência em TIC (Unilab, IEDS e BRISA), descritas em [`fontes.json`](fontes.json):

| ID | Documento | Data | Situação |
|---|---|---|---|
| EDITAL | Edital de seleção | set/2026 | Parcialmente alterado |
| ALTERACAO | Alteração de cronograma e cláusulas | 22/12/2026 | Vigente |
| SITE | FAQ e cronograma da página oficial | coletado em: 23/12/2026 | Pode mudar sem aviso |

O enunciado pede de três a cinco documentos. A página do site reúne dois conteúdos (FAQ e cronograma) e conta como um documento.

## Contradições e desatualizações conhecidas (confira no texto extraído)

1. Prova online do Nivelamento: 21/12/2026 no edital, 28/12/2026 na alteração.
2. Prova presencial: o edital (5.2.13) chama os 100 melhores; a alteração habilita todos os aprovados e revoga o item 5.2.14.
3. Faltas na Imersão (6.1.8.3 a 6.1.8.5): o texto não esclarece a 4ª e a 5ª falta.

**Tratamento:** os três documentos são indexados; cada trecho leva data e vigência no cabeçalho e o prompt manda prevalecer o mais recente. O edital antigo foi mantido porque contém a maioria das regras.

## Verificações

Em 30/12/2026 a página oficial ainda apontava a alteração de 22/12/2026 como a mais recente e o cronograma era o mesmo. Refaça essa conferência antes das execuções finais.

## Fora do corpus

As listas de classificados publicadas no site contêm nomes de pessoas e **não** são usadas.

## Arquivos

- `brutos/`: downloads originais (não versionados).
- `processado/`: texto extraído e `trechos.json` (versionados, para reprodução).
- `indice.json`: vetores e metadados.
