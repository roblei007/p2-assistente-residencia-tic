"""Integração com a API do Gemini: parâmetros, timeout, tentativas limitadas e consumo."""
import time

from .registros import limpar


class ErroLLM(Exception):
    def __init__(self, mensagem, categoria, tentativas=1):
        super().__init__(mensagem)
        self.categoria = categoria
        self.tentativas = tentativas


ESQUEMA = {
    "type": "object",
    "properties": {
        "situacao": {"type": "string", "enum": ["respondida", "sem_informacao", "ambigua", "fora_do_escopo"]},
        "resposta": {"type": "string"},
        "fontes": {"type": "array", "items": {"type": "string"}},
        "ressalvas": {"type": "string"},
    },
    "required": ["situacao", "resposta", "fontes", "ressalvas"],
}


def classificar_erro(erro):
    """Devolve (categoria, pode_tentar_de_novo)."""
    codigo = getattr(erro, "code", None)
    if codigo in (401, 403) or (codigo == 400 and "api key" in str(erro).lower()):
        return "credencial_invalida", False
    if codigo == 429:
        return "limite_de_cota", True
    if codigo in (500, 502, 503, 504):
        return "indisponibilidade", True
    if codigo is not None:
        return "requisicao_invalida", False
    nome = type(erro).__name__.lower()
    if "timeout" in nome:
        return "timeout", True
    if "connect" in nome or "network" in nome:
        return "rede", True
    return "erro_inesperado", False


class ClienteGemini:
    def __init__(self, cfg, chave, cliente=None, dormir=time.sleep):
        from google import genai
        from google.genai import types

        self.cfg = cfg
        self.types = types
        self.dormir = dormir
        self.cliente = cliente or genai.Client(
            api_key=chave,
            http_options=types.HttpOptions(
                timeout=cfg["execucao"]["timeout_segundos"] * 1000,
                retry_options=types.HttpRetryOptions(attempts=1),  # as tentativas são controladas aqui
            ),
        )

    def _com_tentativas(self, chamada):
        maximo = self.cfg["execucao"]["max_tentativas"]
        for tentativa in range(1, maximo + 1):
            try:
                t0 = time.perf_counter()
                return chamada(), round((time.perf_counter() - t0) * 1000), tentativa
            except Exception as e:
                categoria, repetir = classificar_erro(e)
                if not repetir or tentativa == maximo:
                    raise ErroLLM(limpar(e)[:300], categoria, tentativa) from None
                self.dormir(min(60, 10 * 2 ** (tentativa - 1)))

    def gerar(self, sistema, mensagem, formato):
        p = self.cfg["parametros_comuns"]
        opcoes = {"system_instruction": sistema, "max_output_tokens": p["max_output_tokens"]}
        if p.get("thinking_level"):
            opcoes["thinking_config"] = self.types.ThinkingConfig(thinking_level=p["thinking_level"])
        if formato == "estruturado":
            opcoes["response_mime_type"] = "application/json"
            opcoes["response_json_schema"] = ESQUEMA
        config = self.types.GenerateContentConfig(**opcoes)

        resp, latencia, tentativas = self._com_tentativas(lambda: self.cliente.models.generate_content(
            model=self.cfg["modelo"], contents=mensagem, config=config))
        uso = resp.usage_metadata
        candidato = resp.candidates[0] if resp.candidates else None
        fim = getattr(candidato, "finish_reason", None)
        return {
            "texto": (resp.text or "").strip(),
            "latencia_ms": latencia,
            "tentativas": tentativas,
            "motivo_fim": getattr(fim, "name", str(fim)),
            "tokens_entrada": getattr(uso, "prompt_token_count", None),
            "tokens_saida": getattr(uso, "candidates_token_count", None),
            "tokens_pensamento": getattr(uso, "thoughts_token_count", None),
            "tokens_total": getattr(uso, "total_token_count", None),
        }

    def embutir(self, texto):
        """Um texto por chamada: o gemini-embedding-2 pode agregar listas num único vetor."""
        config = self.types.EmbedContentConfig(output_dimensionality=self.cfg["dimensao_embeddings"])
        resp, _, _ = self._com_tentativas(lambda: self.cliente.models.embed_content(
            model=self.cfg["modelo_embeddings"], contents=texto, config=config))
        return list(resp.embeddings[0].values)
