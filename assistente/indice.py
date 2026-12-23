"""Índice vetorial em arquivo JSON e recuperação por similaridade de cosseno."""
import json
import math
import time

from .config import RAIZ

ARQUIVO = RAIZ / "corpus" / "indice.json"


def cosseno(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


# Prefixos recomendados pela documentação do gemini-embedding-2 (não há task_type).
def texto_documento(t):
    return f"title: {t['documento']} - {t['secao']} | text: {t['texto']}"


def texto_consulta(pergunta):
    return f"task: search result | query: {pergunta}"


def indexar(cfg, cliente, trechos, espera=1.0):
    itens = []
    for n, t in enumerate(trechos, 1):
        itens.append({**t, "vetor": cliente.embutir(texto_documento(t))})
        print(f"\rIndexando {n}/{len(trechos)}", end="", flush=True)
        time.sleep(espera)
    print()
    ARQUIVO.write_text(json.dumps({"modelo": cfg["modelo_embeddings"], "dimensao": cfg["dimensao_embeddings"],
                                   "trechos": itens}, ensure_ascii=False), encoding="utf-8")


class Recuperador:
    def __init__(self, cfg, cliente, arquivo=ARQUIVO):
        if not arquivo.exists():
            raise FileNotFoundError("Índice não encontrado. Rode: python -m assistente indexar")
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        if (dados["modelo"], dados["dimensao"]) != (cfg["modelo_embeddings"], cfg["dimensao_embeddings"]):
            raise ValueError("Índice gerado com outro modelo de embeddings. Rode 'indexar' de novo.")
        self.trechos, self.cliente, self.cfg = dados["trechos"], cliente, cfg["recuperacao"]

    def pontuar(self, pergunta):
        v = self.cliente.embutir(texto_consulta(pergunta))
        notas = [({k: t[k] for k in t if k != "vetor"}, cosseno(v, t["vetor"])) for t in self.trechos]
        return sorted(notas, key=lambda x: -x[1])

    def buscar(self, pergunta):
        melhores = self.pontuar(pergunta)[: self.cfg["top_k"]]
        return [{**t, "score": round(s, 4)} for t, s in melhores if s >= self.cfg["score_minimo"]]
