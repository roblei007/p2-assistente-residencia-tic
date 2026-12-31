"""Escolha do cliente de LLM: Gemini ou qualquer serviço compatível com a API da OpenAI.

Permite adotar ou triar outro modelo sem mudar o fluxo. Os dois clientes oferecem
gerar(sistema, mensagem, formato) e embutir(texto).
"""
import json
import os
import time
import urllib.error
import urllib.request

from .config import RAIZ, ErroConfiguracao
from .llm import ClienteGemini, ErroLLM, classificar_erro
from .registros import limpar


def ler_chave(nome):
    try:
        from dotenv import load_dotenv
        load_dotenv(RAIZ / ".env")
    except ImportError:
        pass
    valor = os.getenv(nome, "").strip()
    if not valor:
        raise ErroConfiguracao(f"Credencial ausente: defina {nome} no arquivo .env.")
    return valor


class ClienteCompativel:
    """Cliente mínimo de /chat/completions (Maritaca, Groq, Ollama, LLM institucional compatível)."""

    def __init__(self, cfg, chave="", transporte=None, dormir=time.sleep, embeddings=None):
        if not cfg.get("base_url"):
            raise ErroConfiguracao("Falta 'base_url' para o provedor compatível com OpenAI.")
        self.cfg, self.chave, self.dormir, self._embeddings = cfg, chave, dormir, embeddings
        self.transporte = transporte or self._http

    def _http(self, url, corpo, cabecalhos, timeout):
        req = urllib.request.Request(url, data=json.dumps(corpo).encode("utf-8"), headers=cabecalhos)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError:
            raise
        except urllib.error.URLError as e:
            if isinstance(e.reason, TimeoutError):
                raise TimeoutError(str(e.reason)) from None
            raise ConnectionError(str(e.reason)) from None

    def gerar(self, sistema, mensagem, formato):
        p = self.cfg["parametros_comuns"]
        corpo = {"model": self.cfg["modelo"], "max_tokens": p["max_output_tokens"],
                 "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": mensagem}]}
        if p.get("temperatura") is not None:
            corpo["temperature"] = p["temperatura"]
        if formato == "estruturado" and self.cfg.get("modo_json", True):
            corpo["response_format"] = {"type": "json_object"}
        cabecalhos = {"Content-Type": "application/json", "User-Agent": "assistente-p2"}
        if self.chave:
            cabecalhos["Authorization"] = f"Bearer {self.chave}"
        url = self.cfg["base_url"].rstrip("/") + "/chat/completions"
        maximo = self.cfg["execucao"]["max_tentativas"]
        for tentativa in range(1, maximo + 1):
            try:
                t0 = time.perf_counter()
                resp = self.transporte(url, corpo, cabecalhos, self.cfg["execucao"]["timeout_segundos"])
                latencia = round((time.perf_counter() - t0) * 1000)
                break
            except Exception as e:
                categoria, repetir = classificar_erro(e)
                if not repetir or tentativa == maximo:
                    raise ErroLLM(limpar(e)[:300], categoria, tentativa) from None
                self.dormir(min(60, 10 * 2 ** (tentativa - 1)))
        escolha = (resp.get("choices") or [{}])[0]
        uso = resp.get("usage") or {}
        return {"texto": ((escolha.get("message") or {}).get("content") or "").strip(),
                "latencia_ms": latencia, "tentativas": tentativa,
                "motivo_fim": str(escolha.get("finish_reason")),
                "tokens_entrada": uso.get("prompt_tokens"), "tokens_saida": uso.get("completion_tokens"),
                "tokens_pensamento": (uso.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                "tokens_total": uso.get("total_tokens")}

    def embutir(self, texto):
        """Os embeddings continuam no Gemini, para a recuperação não variar junto com o modelo."""
        if self._embeddings is None:
            self._embeddings = ClienteGemini(self.cfg, ler_chave("GEMINI_API_KEY"))
        return self._embeddings.embutir(texto)


def criar_cliente(cfg, chave=None):
    provedor = cfg.get("provedor", "gemini")
    if provedor == "gemini":
        return ClienteGemini(cfg, chave or ler_chave("GEMINI_API_KEY"))
    if provedor == "openai_compativel":
        nome = cfg.get("chave_env")
        return ClienteCompativel(cfg, chave or (ler_chave(nome) if nome else ""))
    raise ErroConfiguracao(f"Provedor desconhecido: {provedor}")
