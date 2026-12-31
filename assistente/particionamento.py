"""Particionamento por cláusula numerada, preservando o título da seção."""
import json
import re

from .config import RAIZ

CLAUSULA = re.compile(r"^(\d{1,2}\.(?:\d{1,2}\.?)*)\s+\S")


CHAVE_TITULO = re.compile(r"^(ANEXO\s+[IVX]+\b|\d{1,2}(?:\.\d{1,2})*\.)\s*[-–]?\s*(.*)")


def _normalizar(t):
    return " ".join(t.lower().split())


def separar_sumario(texto):
    """Retira o bloco 'Sumário' e devolve (texto, {chave: título}) com os títulos que ele lista."""
    linhas = texto.splitlines()
    inicio = next((i for i, l in enumerate(linhas) if l.strip() == "Sumário"), None)
    if inicio is None:
        return texto, {}
    titulos, entrada, i = {}, "", inicio + 1
    while i < len(linhas):
        linha = linhas[i].strip()
        m = CHAVE_TITULO.match(linha)
        if m and m.group(1) in titulos:  # a chave se repetiu: o corpo começou
            break
        entrada = f"{entrada} {linha}".strip()
        pagina = re.search(r"\s+\d{1,3}$", entrada)
        if pagina:  # entrada completa (pode ocupar mais de uma linha)
            m = CHAVE_TITULO.match(entrada[: pagina.start()])
            if not m:
                break
            titulos[m.group(1)] = m.group(2)
            entrada = ""
        i += 1
    return "\n".join(linhas[:inicio] + linhas[i:]), titulos


def _titulo(linha, sumario):
    """Devolve o nome da seção quando a linha abre uma seção; senão, None."""
    limpa = linha.strip()
    if limpa.lower() in ("cronograma", "perguntas frequentes"):
        return limpa
    if re.match(r"^\d\.\s+O cronograma completo", limpa):
        return "Cronograma completo (alteração)"
    m = CHAVE_TITULO.match(limpa)
    if not m:
        return None
    chave, resto = m.group(1), m.group(2)
    if sumario:  # só é título o que o sumário do documento lista
        esperado = sumario.get(chave)
        if esperado is not None and _normalizar(resto)[:12] == _normalizar(esperado)[:12]:
            return f"{chave} - {esperado}" if chave.startswith("ANEXO") else f"{chave} {esperado}"
        return None
    if chave.startswith("ANEXO"):
        return limpa
    letras = [c for c in resto if c.isalpha()]
    if chave.count(".") == 1 and letras and sum(c.isupper() for c in letras) / len(letras) > 0.7:
        return limpa
    return None


def _unidades(texto):
    """Divide em (seção, unidade). Nova unidade a cada título, cláusula ou pergunta."""
    texto, sumario = separar_sumario(texto)
    secao, atual = "Abertura", []
    for linha in texto.splitlines():
        titulo = _titulo(linha, sumario)
        if titulo or CLAUSULA.match(linha) or linha.endswith("?"):
            if atual:
                yield secao, "\n".join(atual)
                atual = []
        if titulo:
            secao = titulo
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
