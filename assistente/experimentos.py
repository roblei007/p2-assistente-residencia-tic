"""Execução dos conjuntos de casos e geração das planilhas de avaliação."""
import csv
import json
import time
from datetime import datetime

from .config import RAIZ, ErroConfiguracao, obter
from .fluxo import executar

AUTOMATICAS = ["caso", "tipo", "configuracao", "condicao", "repeticao", "data", "modelo", "parametros",
               "resposta", "situacao_esperada", "situacao_modelo", "resposta_esperada", "formato_valido",
               "latencia_ms", "tokens_entrada", "tokens_saida", "tokens_pensamento", "tokens_total", "chamadas",
               "trechos_ids", "fontes", "cobertura_evidencias", "erro"]
MANUAIS = ["nota", "inventou", "comportamento_ok", "fonte_ok", "recuperacao", "causa_erro", "observacao"]
FASES = ("basico", "intermediario", "repeticoes", "rag", "rag_repeticoes")


def carregar_casos():
    d = json.loads((RAIZ / "casos" / "casos_teste.json").read_text(encoding="utf-8"))
    return {c["id"]: c for c in d["casos"]}, d["conjuntos"]


def cobertura(caso, trechos):
    ev = caso.get("evidencias", [])
    if not ev or not trechos:
        return ""
    texto = " ".join(t["texto"] for t in trechos).lower()
    return f"{sum(e.lower() in texto for e in ev)}/{len(ev)}"


def planejar(cfg, fase):
    casos, conjuntos = carregar_casos()
    reps = 3 if fase.endswith("repeticoes") else 1
    if fase.startswith("rag"):
        if not cfg.get("configuracao_recomendada"):
            raise ErroConfiguracao("Defina 'configuracao_recomendada' (A ou B) em config/configuracoes.json, "
                                   "com base nos resultados de A e B, antes da comparação com RAG.")
        variantes = [(cfg["configuracao_recomendada"], False), (cfg["configuracao_recomendada"], True)]
    else:
        variantes = [(nome, False) for nome in cfg["configuracoes"]]
    return [(casos[c], nome, rag, n) for n in range(1, reps + 1) for c in conjuntos[fase] for nome, rag in variantes]


def _chave(caso, conf, condicao, rep):
    return f"{caso}|{conf}|{condicao}|{rep}"


def rodar(cfg, cliente, fase, continuar=None, recuperador=None, pasta=None):
    pasta = pasta or RAIZ / "resultados"
    base = pasta / (continuar or f"{fase}_{datetime.now():%Y%m%d_%H%M%S}")
    detalhes, planilha = base.with_suffix(".jsonl"), base.with_suffix(".csv")
    feitos = set()
    if detalhes.exists():
        for linha in detalhes.read_text(encoding="utf-8").splitlines():
            d = json.loads(linha)
            feitos.add(_chave(d["caso"], d["configuracao"], d["condicao"], d["repeticao"]))
    if fase.startswith("rag") and recuperador is None:
        from .indice import Recuperador
        recuperador = Recuperador(cfg, cliente)
    plano = planejar(cfg, fase)
    novo = not planilha.exists()
    with open(planilha, "a", newline="", encoding="utf-8-sig") as fp, open(detalhes, "a", encoding="utf-8") as fd:
        w = csv.DictWriter(fp, fieldnames=AUTOMATICAS + MANUAIS, extrasaction="ignore", delimiter=";")
        if novo:
            w.writeheader()
        for i, (caso, nome, rag, rep) in enumerate(plano, 1):
            condicao = "com_rag" if rag else "sem_rag"
            if _chave(caso["id"], nome, condicao, rep) in feitos:
                continue
            print(f"[{i}/{len(plano)}] {caso['id']} {nome} {condicao} #{rep}")
            r = executar(cliente, cfg, obter(cfg, nome), caso["pergunta"], rag, caso["id"], recuperador)
            if r["erro"].startswith(("limite_de_cota", "credencial_invalida", "indisponibilidade", "rede", "timeout", "requisicao_invalida")):
                from .registros import registrar
                registrar({"evento": "interrupcao", "caso": caso["id"], "erro": r["erro"]})
                print(f"Execução interrompida de forma controlada: {r['erro']}\n"
                      f"Para retomar: python -m assistente experimento {fase} --continuar {base.name}")
                break
            r.update(repeticao=rep, data=datetime.now().astimezone().isoformat(timespec="seconds"))
            linha = {**r, "tipo": caso["tipo"], "situacao_esperada": caso["situacao_esperada"],
                     "resposta_esperada": caso["resposta_esperada"],
                     "parametros": json.dumps(cfg["parametros_comuns"]),
                     "trechos_ids": " ".join(t["id"] for t in r["trechos"]),
                     "fontes": " ".join(map(str, r["fontes"])),
                     "cobertura_evidencias": cobertura(caso, r["trechos"])}
            fd.write(json.dumps(r, ensure_ascii=False) + "\n")
            w.writerow(linha)
            fd.flush()
            fp.flush()
            time.sleep(cfg["execucao"]["espera_entre_chamadas_segundos"])
    print(f"Planilha para avaliação: {planilha}")
    return planilha
