import json
import urllib.error

import pytest

from assistente import config, experimentos, relatorio
from assistente.config import ErroConfiguracao
from assistente.fluxo import executar
from assistente.particionamento import particionar, separar_sumario
from assistente.provedores import ClienteCompativel
from assistente.triagem import candidatos, cfg_do_candidato, rodar_triagem
from assistente.validacao import validar_resposta


def resposta(texto):
    return {"choices": [{"message": {"content": texto}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 3, "completion_tokens": 2, "total_tokens": 5}}


def compativel(cfg, *itens):
    fila = list(itens)

    def transporte(url, corpo, cabecalhos, timeout):
        assert url.endswith("/chat/completions") and corpo["messages"][0]["role"] == "system"
        item = fila.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    return ClienteCompativel({**cfg, "base_url": "http://x/v1", "modelo": "m"}, transporte=transporte,
                             dormir=lambda s: None)


def test_cliente_compativel_repete_em_503_e_conta_tokens(cfg):
    erro = urllib.error.HTTPError("u", 503, "x", {}, None)
    r = executar(compativel(cfg, erro, resposta("ok")), cfg, config.obter(cfg, "A"), "Qual a bolsa?")
    assert r["erro"] == "" and r["chamadas"] == 2 and r["tokens_total"] == 5


def test_cliente_compativel_credencial_nao_repete(cfg):
    erro = urllib.error.HTTPError("u", 401, "x", {}, None)
    r = executar(compativel(cfg, erro), cfg, config.obter(cfg, "A"), "Qual a bolsa?")
    assert r["erro"].startswith("credencial_invalida") and r["chamadas"] == 1


def test_cercas_de_codigo_sao_tratadas():
    bom = json.dumps({"situacao": "respondida", "resposta": "ok", "fontes": [], "ressalvas": ""})
    valida, _, nota = validar_resposta(f"```json\n{bom}\n```", "estruturado")
    assert valida and "desvio" in nota


def test_rag_exige_recomendada(cfg):
    with pytest.raises(ErroConfiguracao):
        experimentos.planejar(cfg, "rag")


def test_candidatos_trocam_so_o_modelo(cfg):
    for m in candidatos():
        c = cfg_do_candidato(cfg, m)
        assert c["modelo"] == m["modelo"] and c["recuperacao"] == cfg["recuperacao"]


def test_triagem_gera_planilha(cfg, tmp_path):
    class Falso:
        def gerar(self, s, m, f):
            return {"texto": "ok", "latencia_ms": 1, "tentativas": 1, "motivo_fim": "stop",
                    "tokens_entrada": 1, "tokens_saida": 1, "tokens_pensamento": 0, "tokens_total": 2}

    p = rodar_triagem(cfg, ["g35-flash-lite", "local-gemma4"], pasta=tmp_path,
                      fabrica=lambda c: Falso() if c["execucao"] else None)
    linhas = relatorio.ler(p)
    assert len(linhas) == 12 and {l["configuracao"] for l in linhas} == {"g35-flash-lite", "local-gemma4"}


def test_sumario_nao_vira_secao(cfg):
    texto = "Capa\nSumário\n1. Apresentação 3\nANEXO I - Resumo 20\n1. Apresentação\ncorpo\n"
    limpo, titulos = separar_sumario(texto)
    assert titulos == {"1.": "Apresentação", "ANEXO I": "Resumo"} and "Apresentação 3" not in limpo


def test_secoes_do_edital_real(cfg):
    texto = (config.RAIZ / "corpus" / "processado" / "EDITAL.txt").read_text(encoding="utf-8")
    fonte = {"id": "EDITAL", "titulo": "E", "data": "d", "vigencia": "v", "url": "u"}
    trechos = particionar(texto, fonte)
    secao = {c: next(t["secao"] for t in trechos if f"\n{c} " in f"\n{t['texto']}")
             for c in ("3.1.", "5.2.21.", "7.1.")}
    assert secao["3.1."].startswith("3.") and secao["5.2.21."].startswith("5.2.") and secao["7.1."].startswith("7.")
    assert not any(t["secao"].startswith("Anexo") for t in trechos)
