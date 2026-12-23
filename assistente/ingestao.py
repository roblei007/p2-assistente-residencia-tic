"""Leitura e preparação dos documentos: download, extração de texto e limpeza."""
import json
import re
import urllib.request
from collections import Counter
from datetime import date
from html.parser import HTMLParser

from .config import RAIZ

BRUTOS = RAIZ / "corpus" / "brutos"
PROCESSADO = RAIZ / "corpus" / "processado"


class _Texto(HTMLParser):
    BLOCOS = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "br", "section", "summary", "details", "table", "button"}
    IGNORAR = {"script", "style", "noscript", "svg", "nav", "footer"}

    def __init__(self):
        super().__init__()
        self.partes, self.pulo = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.IGNORAR:
            self.pulo += 1
        elif tag in self.BLOCOS:
            self.partes.append("\n")
        elif tag in ("td", "th"):
            self.partes.append(" | ")

    def handle_endtag(self, tag):
        if tag in self.IGNORAR:
            self.pulo = max(0, self.pulo - 1)
        elif tag in self.BLOCOS:
            self.partes.append("\n")

    def handle_data(self, dado):
        if not self.pulo and dado.strip():
            self.partes.append(dado.strip() + " ")


def texto_de_html(html):
    p = _Texto()
    p.feed(html)
    linhas = [re.sub(r"[ \t]+", " ", l).strip(" |") for l in "".join(p.partes).splitlines()]
    texto = "\n".join(l for l in linhas if l)
    # O bloco de links para listas de classificados não faz parte do corpus.
    ini, fim = texto.find("Resultados\n"), texto.find("\nCronograma")
    if 0 <= ini < fim:
        texto = texto[:ini] + texto[fim + 1:]
    return texto.strip()


def limpar_paginas(paginas):
    """Remove cabeçalhos/rodapés repetidos e números de página soltos."""
    contagem = Counter(l.strip() for p in paginas for l in set(p.splitlines()) if l.strip())
    repetidas = {l for l, n in contagem.items() if len(paginas) >= 4 and n > len(paginas) * 0.6}
    saida = []
    for p in paginas:
        linhas = [re.sub(r"[ \t]+", " ", l).strip() for l in p.splitlines()]
        saida.append("\n".join(l for l in linhas
                               if l and l not in repetidas and not re.fullmatch(r"(Página\s*)?\d{1,3}(\s*de\s*\d+)?", l)))
    return saida


def baixar(fonte):
    """Usa o arquivo já salvo em corpus/brutos/ quando existir (.txt, .pdf ou .html)."""
    for ext in ("txt", "pdf", "html"):
        destino = BRUTOS / f"{fonte['id']}.{ext}"
        if destino.exists():
            return destino
    destino = BRUTOS / f"{fonte['id']}.{fonte['tipo']}"
    BRUTOS.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(fonte["url"], headers={"User-Agent": "Mozilla/5.0 (projeto academico P2)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        destino.write_bytes(resp.read())
    return destino


def extrair(caminho):
    if caminho.suffix == ".pdf":
        from pypdf import PdfReader
        return "\n".join(limpar_paginas([p.extract_text() or "" for p in PdfReader(caminho).pages]))
    conteudo = caminho.read_text(encoding="utf-8", errors="replace")
    return texto_de_html(conteudo) if caminho.suffix == ".html" else conteudo


def ingerir():
    fontes = json.loads((RAIZ / "corpus" / "fontes.json").read_text(encoding="utf-8"))
    PROCESSADO.mkdir(parents=True, exist_ok=True)
    falhas = []
    for f in fontes:
        try:
            texto = extrair(baixar(f))
            minimo = 1500 if f["tipo"] == "html" else 500
            if len(texto) < minimo or (f["id"] == "SITE" and ("bolsa" not in texto.lower() or texto.count("?") < 3)):
                raise ValueError("texto extraído curto ou incompleto (página pode depender de JavaScript)")
            (PROCESSADO / f"{f['id']}.txt").write_text(texto, encoding="utf-8")
            print(f"OK    {f['id']}: {len(texto)} caracteres")
        except Exception as e:
            falhas.append(f["id"])
            (BRUTOS / f"{f['id']}.html").unlink(missing_ok=True)
            print(f"FALHA {f['id']}: {e}\n      Salve o conteúdo manualmente em corpus/brutos/{f['id']}."
                  f"{'txt' if f['tipo'] == 'html' else 'pdf'} e rode de novo. URL: {f['url']}")
    print(f"Data da coleta: {date.today():%d/%m/%Y} (anote em corpus/README.md)")
    return falhas
