"""Validação da entrada e da saída."""
import json
import re

SITUACOES = {"respondida", "sem_informacao", "ambigua", "fora_do_escopo"}


class ErroEntrada(Exception):
    pass


def preparar_pergunta(texto, maximo=1000):
    limpo = " ".join((texto or "").split())
    if not limpo:
        raise ErroEntrada("Pergunta vazia.")
    if len(limpo) < 5:
        raise ErroEntrada("Pergunta incompleta.")
    if len(limpo) > maximo:
        raise ErroEntrada(f"Pergunta com mais de {maximo} caracteres.")
    return limpo


def validar_resposta(texto, formato):
    """Retorna (valida, dados, problema). Não corrige conteúdo, só confere o formato."""
    if not texto:
        return False, None, "resposta vazia"
    if formato == "livre":
        return True, {"resposta": texto}, None
    cerca = re.fullmatch(r"\s*```(?:json)?\s*(.*?)\s*```\s*", texto, re.S)
    try:
        dados = json.loads(cerca.group(1) if cerca else texto)
    except json.JSONDecodeError:
        return False, None, "JSON inválido"
    if not isinstance(dados, dict):
        return False, None, "JSON não é um objeto"
    faltam = {"situacao", "resposta", "fontes", "ressalvas"} - dados.keys()
    if faltam:
        return False, dados, f"campos ausentes: {', '.join(sorted(faltam))}"
    if dados["situacao"] not in SITUACOES:
        return False, dados, "situação fora da lista"
    if not isinstance(dados["fontes"], list) or not str(dados["resposta"]).strip():
        return False, dados, "tipos ou conteúdo inválidos"
    return True, dados, "desvio tratado: cercas de código" if cerca else None
