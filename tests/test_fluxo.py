import json
from types import SimpleNamespace

import pytest

from assistente import config
from assistente.fluxo import executar, montar_mensagem, montar_sistema
from assistente.llm import ClienteGemini, ErroLLM
from assistente.validacao import ErroEntrada, preparar_pergunta, validar_resposta

VALIDA = json.dumps({"situacao": "respondida", "resposta": "ok", "fontes": [], "ressalvas": ""})


class ErroAPI(Exception):
    def __init__(self, code, msg="falha"):
        super().__init__(msg)
        self.code = code


def cliente_com(cfg, *comportamentos):
    """Cliente real com o transporte simulado: cada item é um texto ou uma exceção."""
    fila = list(comportamentos)

    def generate_content(**_):
        item = fila.pop(0)
        if isinstance(item, Exception):
            raise item
        uso = SimpleNamespace(prompt_token_count=10, candidates_token_count=5,
                              thoughts_token_count=0, total_token_count=15)
        return SimpleNamespace(text=item, usage_metadata=uso, candidates=[])

    falso = SimpleNamespace(models=SimpleNamespace(generate_content=generate_content))
    return ClienteGemini(cfg, "x", cliente=falso, dormir=lambda s: None)


@pytest.mark.parametrize("entrada", ["", "   ", "oi", "a" * 2000])
def test_entrada_invalida(entrada):
    with pytest.raises(ErroEntrada):
        preparar_pergunta(entrada)


@pytest.mark.parametrize("texto", ["", "não é json", '{"resposta": "x"}', "[1]"])
def test_saida_estruturada_invalida(texto):
    assert not validar_resposta(texto, "estruturado")[0]


def test_nova_tentativa_em_503(cfg):
    r = executar(cliente_com(cfg, ErroAPI(503), VALIDA), cfg, config.obter(cfg, "B"), "Qual a bolsa?")
    assert r["erro"] == "" and r["chamadas"] == 2 and r["tokens_total"] == 15


def test_tentativas_sao_limitadas(cfg):
    r = executar(cliente_com(cfg, *[ErroAPI(503)] * 3), cfg, config.obter(cfg, "B"), "Qual a bolsa?")
    assert r["erro"].startswith("indisponibilidade") and r["chamadas"] == 3


def test_credencial_invalida_nao_repete(cfg):
    with pytest.raises(ErroLLM) as e:
        cliente_com(cfg, ErroAPI(400, "API key not valid")).gerar("s", "m", "livre")
    assert e.value.categoria == "credencial_invalida" and e.value.tentativas == 1


def test_timeout(cfg):
    class ReadTimeout(Exception):
        pass
    r = executar(cliente_com(cfg, *[ReadTimeout()] * 3), cfg, config.obter(cfg, "A"), "Qual a bolsa?")
    assert r["erro"].startswith("timeout")


def test_resposta_fora_do_formato_nao_e_apresentada(cfg):
    r = executar(cliente_com(cfg, "texto solto"), cfg, config.obter(cfg, "B"), "Qual a bolsa?")
    assert not r["formato_valido"] and "texto solto" not in r["resposta"]


def test_sem_rag_e_com_rag_diferem_so_no_contexto(cfg):
    trecho = {"id": "X-001", "documento": "D", "data": "2026", "vigencia": "v", "secao": "s", "texto": "conteúdo"}
    sem, com = montar_mensagem("P?"), montar_mensagem("P?", [trecho])
    assert com.endswith(sem) and "conteúdo" in com and "CONTEXTO" not in sem
    assert montar_sistema(config.obter(cfg, "B")) == montar_sistema(config.obter(cfg, "B"))


def test_prompts_das_configs_diferem_so_no_formato(cfg):
    a, b = (montar_sistema(config.obter(cfg, n)) for n in "AB")
    assert a.split("Formato da resposta:")[0] == b.split("Formato da resposta:")[0]


def test_sem_trechos_nao_chama_llm(cfg):
    vazio = SimpleNamespace(buscar=lambda p: [])
    r = executar(cliente_com(cfg), cfg, config.obter(cfg, "B"), "Qual a bolsa?", rag=True, recuperador=vazio)
    assert r["situacao_modelo"] == "sem_informacao" and r["chamadas"] == 0


def test_configuracao_invalida(cfg):
    with pytest.raises(config.ErroConfiguracao):
        config.obter(cfg, "Z")
