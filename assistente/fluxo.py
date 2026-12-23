"""Fluxo: preparar pergunta -> (recuperar) -> compor -> chamar LLM -> validar -> registrar."""
import json

from . import registros
from .config import RAIZ
from .llm import ErroLLM
from .registros import Etapa
from .validacao import ErroEntrada, preparar_pergunta, validar_resposta

SEM_BASE = ("Não encontrei base documental suficiente para responder. "
            "Consulte a organização do programa pelos canais oficiais.")


def montar_sistema(conf):
    base = (RAIZ / "prompts" / "sistema_v1.md").read_text(encoding="utf-8")
    formato = (RAIZ / conf["prompt_formato"]).read_text(encoding="utf-8")
    return f"{base.strip()}\n\n{formato.strip()}"


def montar_mensagem(pergunta, trechos=None):
    """Sem RAG: só a pergunta. Com RAG: o mesmo, precedido do CONTEXTO."""
    if trechos is None:
        return f"PERGUNTA: {pergunta}"
    blocos = "\n\n".join(
        f"[{t['id']}] {t['documento']} ({t['data']}; {t['vigencia']}) | {t['secao']}\n{t['texto']}" for t in trechos)
    modelo = (RAIZ / "prompts" / "contexto_rag_v1.md").read_text(encoding="utf-8")
    return f"{modelo.replace('{trechos}', blocos).strip()}\n\nPERGUNTA: {pergunta}"


def executar(cliente, cfg, conf, pergunta, rag=False, caso="avulso", recuperador=None):
    """Executa o fluxo e registra a situação final, com ou sem falha."""
    r = _executar(cliente, cfg, conf, pergunta, rag, caso, recuperador)
    registros.registrar({"evento": "situacao_final", "caso": caso, "configuracao": conf["id"],
                         "condicao": r["condicao"], "modelo": cfg["modelo"], "situacao": "erro" if r["erro"] else "ok",
                         "chamadas": r["chamadas"], "tokens_total": r["tokens_total"], "erro": r["erro"]})
    return r


def _executar(cliente, cfg, conf, pergunta, rag, caso, recuperador):
    condicao = "com_rag" if rag else "sem_rag"
    ctx = (caso, conf["id"], condicao)
    r = {"caso": caso, "configuracao": conf["id"], "condicao": condicao, "modelo": cfg["modelo"],
         "pergunta": pergunta, "trechos": [], "fontes": [], "resposta": "", "situacao_modelo": "",
         "formato_valido": False, "latencia_ms": None, "tokens_total": None, "chamadas": 0, "erro": ""}
    try:
        with Etapa("preparar_pergunta", *ctx):
            limpa = preparar_pergunta(pergunta, cfg["execucao"]["max_caracteres_pergunta"])

        trechos = None
        if rag:
            with Etapa("recuperar", *ctx) as e:
                if recuperador is None:
                    from .indice import Recuperador
                    recuperador = Recuperador(cfg, cliente)
                trechos = recuperador.buscar(limpa)
                r["trechos"] = trechos
                e.resultado = {"trechos": [{"id": t["id"], "score": t["score"]} for t in trechos]}
            if not trechos:
                r.update(resposta=SEM_BASE, situacao_modelo="sem_informacao", formato_valido=True,
                         latencia_ms=0, tokens_total=0)
                return r

        with Etapa("compor_prompt", *ctx) as e:
            sistema, mensagem = montar_sistema(conf), montar_mensagem(limpa, trechos)
            r["prompt_sistema"], r["prompt_mensagem"] = sistema, mensagem
            e.resultado = {"caracteres": len(sistema) + len(mensagem)}

        with Etapa("chamar_llm", *ctx) as e:
            saida = cliente.gerar(sistema, mensagem, conf["formato"])
            r.update({k: v for k, v in saida.items() if k != "texto"})
            r["chamadas"] = saida["tentativas"]
            r["resposta_bruta"] = saida["texto"]
            e.resultado = {k: saida[k] for k in ("tentativas", "latencia_ms", "tokens_total", "motivo_fim")}

        with Etapa("validar_resposta", *ctx) as e:
            valida, dados, problema = validar_resposta(saida["texto"], conf["formato"])
            r["formato_valido"] = valida
            if valida:
                r["resposta"] = dados["resposta"]
                r["situacao_modelo"] = dados.get("situacao", "")
                r["fontes"] = dados.get("fontes", [])
                r["ressalvas"] = dados.get("ressalvas", "")
            else:
                r["erro"] = f"formato: {problema}"
                r["resposta"] = "A resposta veio fora do formato esperado e não será apresentada como válida."
            e.resultado = {"formato_valido": valida, "problema": problema}
    except ErroEntrada as e:
        r["erro"] = f"entrada: {e}"
        r["resposta"] = str(e)
    except ErroLLM as e:
        r["erro"] = f"{e.categoria}: {e}"
        r["chamadas"] = e.tentativas
        r["resposta"] = "Não foi possível concluir a execução: o serviço do LLM falhou."
    return r


def exibir(r):
    linhas = [f"Configuração {r['configuracao']} | {r['condicao']} | {r['modelo']}", "", r["resposta"]]
    if r.get("ressalvas"):
        linhas.append(f"\nRessalvas: {r['ressalvas']}")
    if r["fontes"]:
        linhas.append(f"Fontes: {', '.join(r['fontes'])}")
    if r["trechos"]:
        linhas.append("\nTrechos recuperados:")
        linhas += [f"  [{t['id']}] score={t['score']:.3f} {t['secao'][:60]}" for t in r["trechos"]]
    if r["erro"]:
        linhas.append(f"\nERRO: {r['erro']}")
    linhas.append(f"\nLatência: {r['latencia_ms']} ms | Tokens: {r['tokens_total']}")
    return "\n".join(linhas)
