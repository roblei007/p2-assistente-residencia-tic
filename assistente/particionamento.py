"""Particionamento por cláusula numerada, preservando o título da seção."""
import json
import re

from .config import RAIZ

CLAUSULA = re.compile(r"^(\d{1,2}\.(?:\d{1,2}\.?)*)\s+\S")
ANEXO = re.compile(r"^ANEXO\s+[IVX]+\b", re.I)


def _e_titulo(linha):
    """Seção: ANEXO, item de um nível em maiúsculas, ou cabeçalhos da página do site."""
    if ANEXO.match(linha):
        return True
    m = re.match(r"^\d{1,2}\.\s+(.+)", linha)
    if m:
        letras = [c for c in m.group(1) if c.isalpha()]
        return bool(letras) and sum(c.isupper() for c in letras) / len(letras) > 0.7
    return linha.lower().strip() in ("cronograma", "perguntas frequentes")


def _unidades(texto):
    """Divide em (seção, unidade). Nova unidade a cada cláusula ou pergunta."""
    secao, atual = "Abertura", []
    for linha in texto.splitlines():
        titulo = _e_titulo(linha)
        if titulo or CLAUSULA.match(linha) or linha.endswith("?"):
            if atual:
                yield secao, "\n".join(atual)
                atual = []
        if titulo:
            secao = linha.strip()
        atual.append(linha)
    if atual:
        yield secao, "\n".join(atual)


def _fatiar(unidade, maximo):
    """Divide uma unidade longa por linhas (e por palavras, se uma linha só estourar)."""
    linhas = []
    for l in unidade.splitlines():
        while len(l) > maximo:
            corte = l.rfind(" ", 0, maximo)
            corte = corte if corte > 0 else maximo
            linhas.append(l[:corte])
            l = l[corte:].strip()
        linhas.append(l)
    bloco = ""
    for l in linhas:
        if bloco and len(bloco) + len(l) + 1 > maximo:
            yield bloco
            bloco = ""
        bloco = f"{bloco}\n{l}" if bloco else l
    if bloco:
        yield bloco


def particionar(texto, fonte, alvo=900, maximo=1500, maximo_tabela=3000):
    blocos, secao_atual, buffer = [], None, ""

    def fechar():
        nonlocal buffer
        if buffer.strip():
            blocos.append((secao_atual, buffer.strip()))
        buffer = ""

    for secao, unidade in _unidades(texto):
        limite = maximo_tabela if "cronograma" in secao.lower() else maximo
        meta = limite if "cronograma" in secao.lower() else alvo
        if secao != secao_atual or len(buffer) + len(unidade) > limite:
            fechar()
            secao_atual = secao
        for parte in _fatiar(unidade, limite):
            if buffer and len(buffer) + len(parte) > limite:
                fechar()
            buffer = f"{buffer}\n{parte}" if buffer else parte
            if len(buffer) >= meta:
                fechar()
    fechar()
    return [{"id": f"{fonte['id']}-{i:03d}", "documento": fonte["titulo"], "doc_id": fonte["id"],
             "data": fonte["data"], "vigencia": fonte["vigencia"], "url": fonte["url"],
             "secao": secao, "texto": t} for i, (secao, t) in enumerate(blocos, 1)]


def particionar_corpus(cfg):
    fontes = json.loads((RAIZ / "corpus" / "fontes.json").read_text(encoding="utf-8"))
    p, pasta, trechos = cfg["particionamento"], RAIZ / "corpus" / "processado", []
    for f in fontes:
        arquivo = pasta / f"{f['id']}.txt"
        if not arquivo.exists():
            raise FileNotFoundError(f"Falta {arquivo.name}. Rode antes: python -m assistente ingerir")
        trechos += particionar(arquivo.read_text(encoding="utf-8"), f, p["tamanho_alvo"],
                               p["tamanho_maximo"], p["tamanho_maximo_tabela"])
    (pasta / "trechos.json").write_text(json.dumps(trechos, ensure_ascii=False, indent=1), encoding="utf-8")
    return trechos
