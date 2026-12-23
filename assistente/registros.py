"""Registros de execução em JSON Lines, sem credenciais."""
import json
import re
import time
from datetime import datetime

from .config import RAIZ

_CHAVE = re.compile(r"(AIza[0-9A-Za-z_\-]{10,}|key=[^&\s\"']+)")


def limpar(texto):
    """Remove qualquer coisa parecida com chave de API."""
    return _CHAVE.sub("[REMOVIDO]", str(texto))


def agora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def registrar(evento, arquivo=None):
    arquivo = arquivo or RAIZ / "registros" / f"execucoes_{datetime.now():%Y-%m-%d}.jsonl"
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    with open(arquivo, "a", encoding="utf-8") as f:
        f.write(limpar(json.dumps({"data": agora(), **evento}, ensure_ascii=False)) + "\n")


class Etapa:
    """Mede e registra uma etapa do fluxo: início, resultado, tempo e erro."""

    def __init__(self, nome, caso, configuracao, condicao):
        self.base = {"caso": caso, "configuracao": configuracao, "condicao": condicao, "etapa": nome}
        self.resultado = {}

    def __enter__(self):
        self.t0 = time.perf_counter()
        registrar({**self.base, "evento": "inicio"})
        return self

    def __exit__(self, tipo, erro, tb):
        evento = {**self.base, "evento": "fim", "tempo_ms": round((time.perf_counter() - self.t0) * 1000),
                  "situacao": "erro" if erro else "ok", **self.resultado}
        if erro:
            evento["erro"] = f"{tipo.__name__}: {limpar(erro)[:300]}"
        registrar(evento)
        return False
