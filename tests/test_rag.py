import json

from assistente import experimentos, relatorio
from assistente.indice import Recuperador, cosseno
from assistente.ingestao import limpar_paginas, texto_de_html
from assistente.particionamento import particionar

FONTE = {"id": "T", "titulo": "Teste", "data": "2026", "vigencia": "v", "url": "u"}
TEXTO = """1. DAS DISPOSIÇÕES
1.1. Primeira regra.
1.2. Segunda regra.
8. CRONOGRAMA
Prova online | 28/12/2026
Prova presencial | 12/1/2027
ANEXO I
Passo a passo."""


def test_particiona_por_secao_e_preserva_titulo():
    t = particionar(TEXTO, FONTE)
    assert [x["secao"] for x in t] == ["1. DAS DISPOSIÇÕES", "8. CRONOGRAMA", "ANEXO I"]
    assert "12/1/2027" in t[1]["texto"] and t[0]["id"] == "T-001"


def test_respeita_tamanho_maximo():
    longo = "1. REGRAS\n" + " ".join(["palavra"] * 1000)
    assert all(len(x["texto"]) <= 1500 for x in particionar(longo, FONTE))


def test_limpeza_de_pdf_e_html():
    assert "Rodapé" not in "".join(limpar_paginas([f"texto {i}\nRodapé\n{i}" for i in range(5)]))
    html = "<nav>menu</nav><h2>Resultados</h2><p>Fulano</p><h2>Cronograma</h2><table><tr><td>Bolsa</td></tr></table>"
    assert texto_de_html(html).startswith("Cronograma") and "Fulano" not in texto_de_html(html)


def test_recuperacao_ordena_e_filtra(cfg, tmp_path):
    arq = tmp_path / "i.json"
    arq.write_text(json.dumps({"modelo": cfg["modelo_embeddings"], "dimensao": cfg["dimensao_embeddings"],
                               "trechos": [{"id": "a", "vetor": [1, 0]}, {"id": "b", "vetor": [0, 1]},
                                           {"id": "c", "vetor": [1, 1]}]}), encoding="utf-8")

    class Falso:
        def embutir(self, _):
            return [1, 0]

    assert [t["id"] for t in Recuperador(cfg, Falso(), arq).buscar("x")] == ["a", "c"]
    assert cosseno([0, 0], [1, 0]) == 0


def test_plano_e_experimento_completo(cfg, tmp_path):
    assert len(experimentos.planejar(cfg, "basico")) == 12
    assert len(experimentos.planejar(cfg, "repeticoes")) == 18
    cfg["configuracao_recomendada"] = "B"
    assert len(experimentos.planejar(cfg, "rag_repeticoes")) == 18
    assert len(experimentos.planejar(cfg, "intermediario")) == 28

    class Cliente:
        def gerar(self, s, m, formato):
            texto = json.dumps({"situacao": "respondida", "resposta": "ok; com\nquebra", "fontes": [], "ressalvas": ""})
            return {"texto": texto if formato == "estruturado" else "ok", "latencia_ms": 5, "tentativas": 1,
                    "motivo_fim": "STOP", "tokens_entrada": 1, "tokens_saida": 1, "tokens_pensamento": 0,
                    "tokens_total": 2}

    planilha = experimentos.rodar(cfg, Cliente(), "basico", pasta=tmp_path)
    linhas = relatorio.ler(planilha)
    assert len(linhas) == 12 and "Nota média" in relatorio.sintetizar(linhas)
    experimentos.rodar(cfg, Cliente(), "basico", continuar=planilha.stem, pasta=tmp_path)
    assert len(relatorio.ler(planilha)) == 12  # retomar não duplica
