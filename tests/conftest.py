import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from assistente import config, registros  # noqa: E402


@pytest.fixture(autouse=True)
def registros_temporarios(tmp_path, monkeypatch):
    """Os testes não escrevem nos registros reais do projeto."""
    original = registros.registrar
    monkeypatch.setattr(registros, "registrar", lambda ev, arquivo=None: original(ev, tmp_path / "log.jsonl"))


@pytest.fixture
def cfg():
    c = config.carregar()
    c["execucao"]["espera_entre_chamadas_segundos"] = 0
    return c
