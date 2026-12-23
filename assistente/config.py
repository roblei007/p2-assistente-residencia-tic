"""Leitura e validação da configuração do projeto."""
import json
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class ErroConfiguracao(Exception):
    """Configuração ausente ou inválida."""


def carregar(caminho=None):
    caminho = Path(caminho or RAIZ / "config" / "configuracoes.json")
    try:
        cfg = json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErroConfiguracao(f"Arquivo de configuração não encontrado: {caminho}")
    except json.JSONDecodeError as e:
        raise ErroConfiguracao(f"Configuração com JSON inválido: {e}")
    for chave in ("modelo", "parametros_comuns", "execucao", "configuracoes"):
        if chave not in cfg:
            raise ErroConfiguracao(f"Falta a chave '{chave}' na configuração.")
    return cfg


def obter(cfg, nome):
    """Retorna a configuração de geração 'A', 'B'..."""
    if nome not in cfg["configuracoes"]:
        validas = ", ".join(cfg["configuracoes"])
        raise ErroConfiguracao(f"Configuração '{nome}' não existe. Use: {validas}.")
    conf = cfg["configuracoes"][nome]
    if conf.get("formato") not in ("livre", "estruturado"):
        raise ErroConfiguracao(f"Formato inválido na configuração '{nome}'.")
    return {"id": nome, **conf}


def chave_api():
    try:
        from dotenv import load_dotenv
        load_dotenv(RAIZ / ".env")
    except ImportError:
        pass
    chave = os.getenv("GEMINI_API_KEY", "").strip()
    if not chave:
        raise ErroConfiguracao("Credencial ausente: defina GEMINI_API_KEY no arquivo .env.")
    return chave
