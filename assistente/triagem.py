"""Triagem opcional de modelos, ANTES de fixar o LLM do estudo.

Não substitui a comparação obrigatória do P2 (duas configurações do MESMO modelo).
"""
import copy
import csv
import json
import os
import time
from datetime import datetime

from .config import RAIZ, ErroConfiguracao, obter
from .experimentos import AUTOMATICAS, MANUAIS, carregar_casos, cobertura
from .fluxo import executar
from .provedores import criar_cliente

ARQUIVO = RAIZ / "config" / "modelos_candidatos.json"


def candidatos():
    return json.loads(ARQUIVO.read_text(encoding="utf-8"))["modelos"]


def listar():
    try:
        from dotenv import load_dotenv
        load_dotenv(RAIZ / ".env")
    except ImportError:
        pass
    linhas = [f"{'ID':<20}{'ativo':<7}{'chave no .env':<16}modelo"]
    for m in candidatos():
        nome = m.get("chave_env") or ("GEMINI_API_KEY" if m["provedor"] == "gemini" else None)
        chave = "não precisa" if not nome else ("sim" if os.getenv(nome) else f"falta {nome}")
        linhas.append(f"{m['id']:<20}{'sim' if m.get('ativo') else 'não':<7}{chave:<16} {m['modelo']}")
    return "\n".join(linhas)


def cfg_do_candidato(cfg, m):
    """Mesmo projeto, trocando só o que identifica o modelo."""
    c = copy.deepcopy(cfg)
    for chave in ("provedor", "modelo", "base_url", "chave_env", "modo_json"):
        c.pop(chave, None)
        if chave in m:
            c[chave] = m[chave]
    c["parametros_comuns"]["thinking_level"] = m.get("thinking_level")
    return c


def rodar_triagem(cfg, ids=None, rag=False, pasta=None, fabrica=criar_cliente, recuperador=None):
    todos = {m["id"]: m for m in candidatos()}
    desconhecidos = [i for i in ids or [] if i not in todos]
    if desconhecidos:
        raise ErroConfiguracao(f"Modelo(s) desconhecido(s): {', '.join(desconhecidos)}. Veja: python -m assistente modelos")
    escolhidos = [todos[i] for i in ids] if ids else [m for m in todos.values() if m.get("ativo")]
    casos, conjuntos = carregar_casos()
    if rag and recuperador is None:
        from .indice import Recuperador
        recuperador = Recuperador(cfg, criar_cliente({**cfg, "provedor": "gemini"}))
    condicao = "com_rag" if rag else "sem_rag"
    planilha = (pasta or RAIZ / "resultados") / f"triagem_{datetime.now():%Y%m%d_%H%M%S}.csv"
    with open(planilha, "w", newline="", encoding="utf-8-sig") as fp, \
            open(planilha.with_suffix(".jsonl"), "w", encoding="utf-8") as fd:
        w = csv.DictWriter(fp, fieldnames=AUTOMATICAS + MANUAIS, extrasaction="ignore", delimiter=";")
        w.writeheader()
        for m in escolhidos:
            c = cfg_do_candidato(cfg, m)
            try:
                cliente = fabrica(c)
            except ErroConfiguracao as e:
                print(f"{m['id']}: pulado ({e})")
                continue
            for cid in conjuntos["basico"]:
                print(f"{m['id']} {cid} {condicao}")
                caso = casos[cid]
                r = executar(cliente, c, obter(c, "A"), caso["pergunta"], rag, cid, recuperador)
                # na triagem, a coluna "configuracao" identifica o modelo (formato livre para todos)
                r.update(configuracao=m["id"], repeticao=1,
                         data=datetime.now().astimezone().isoformat(timespec="seconds"))
                fd.write(json.dumps(r, ensure_ascii=False) + "\n")
                w.writerow({**r, "tipo": caso["tipo"], "situacao_esperada": caso["situacao_esperada"],
                            "resposta_esperada": caso["resposta_esperada"],
                            "parametros": json.dumps(c["parametros_comuns"]),
                            "trechos_ids": " ".join(t["id"] for t in r["trechos"]), "fontes": "",
                            "cobertura_evidencias": cobertura(caso, r["trechos"])})
                fp.flush()
                if r["erro"].startswith(("credencial_invalida", "rede", "requisicao_invalida", "limite_de_cota")):
                    print(f"{m['id']}: interrompido ({r['erro']})")
                    break
                time.sleep(m.get("espera_segundos", c["execucao"]["espera_entre_chamadas_segundos"]))
    print(f"Planilha para avaliação: {planilha}")
    return planilha
