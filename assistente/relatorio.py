"""Sintetiza as planilhas avaliadas e insere as tabelas no RELATORIO_EXECUCAO.md."""
import csv
import statistics as st

from .config import RAIZ
from .experimentos import FASES


def _num(valor):
    try:
        return float(str(valor).replace(",", "."))
    except ValueError:
        return None


def ler(caminho):
    try:
        texto = caminho.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:  # planilha salva pelo Excel em Windows
        texto = caminho.read_text(encoding="cp1252")
    sep = ";" if texto.split("\n", 1)[0].count(";") > 3 else ","
    return list(csv.DictReader(texto.splitlines(keepends=True), delimiter=sep))


def _f(x, casas=2):
    return "—" if x is None else f"{x:.{casas}f}".replace(".", ",")


def sintetizar(linhas):
    grupos = {}
    for l in linhas:
        grupos.setdefault((l["configuracao"], l["condicao"]), []).append(l)
    saida = ["| Config. | Condição | Execuções | Avaliadas | Nota média | Inventou (S) | Comportamento ok | "
             "Latência mediana (ms) | Tokens médios | Erros |", "|---|---|---|---|---|---|---|---|---|---|"]
    for (conf, cond), g in sorted(grupos.items()):
        notas = [n for n in (_num(x["nota"]) for x in g) if n is not None]
        lat = [n for n in (_num(x["latencia_ms"]) for x in g) if n]
        tok = [n for n in (_num(x["tokens_total"]) for x in g) if n]
        inv = sum(x["inventou"].strip().upper() == "S" for x in g)
        comp = sum(x["comportamento_ok"].strip().upper() == "S" for x in g)
        erros = sum(bool(x["erro"]) for x in g)
        saida.append(f"| {conf} | {cond} | {len(g)} | {len(notas)} | {_f(st.mean(notas) if notas else None)} | "
                     f"{inv if notas else '—'} | {f'{comp}/{len(g)}' if notas else '—'} | "
                     f"{_f(st.median(lat) if lat else None, 0)} | {_f(st.mean(tok) if tok else None, 0)} | {erros} |")
    return "\n".join(saida)


def consistencia(linhas):
    grupos = {}
    for l in linhas:
        grupos.setdefault((l["caso"], l["configuracao"], l["condicao"]), []).append(l)
    saida = ["| Caso | Config. | Condição | Notas | Respostas distintas | Situações | Latência min–máx (ms) |",
             "|---|---|---|---|---|---|---|"]
    for (caso, conf, cond), g in sorted(grupos.items()):
        lat = [int(n) for n in (_num(x["latencia_ms"]) for x in g) if n is not None]
        saida.append(f"| {caso} | {conf} | {cond} | {', '.join(x['nota'] or '—' for x in g)} | "
                     f"{len({x['resposta'].strip() for x in g})}/{len(g)} | "
                     f"{', '.join(sorted({x['situacao_modelo'] or '—' for x in g}))} | "
                     f"{f'{min(lat)}–{max(lat)}' if lat else '—'} |")
    return "\n".join(saida)


def detalhar(linhas):
    saida = ["| Caso | Config. | Condição | Qualidade | Latência (ms) | Tokens | Observações |",
             "|---|---|---|---|---|---|---|"]
    for l in sorted(linhas, key=lambda x: (x["caso"], x["configuracao"], x["condicao"])):
        obs = (l["observacao"] or l["erro"]).replace("|", "/").replace("\n", " ")
        saida.append(f"| {l['caso']} | {l['configuracao']} | {l['condicao']} | {l['nota'] or '—'} | "
                     f"{l['latencia_ms']} | {l['tokens_total']} | {obs} |")
    return "\n".join(saida)


def substituir(texto, marcador, conteudo):
    ini, fim = f"<!-- {marcador}:inicio -->", f"<!-- {marcador}:fim -->"
    if ini not in texto or fim not in texto:
        return texto
    return f"{texto.split(ini)[0]}{ini}\n{conteudo}\n{fim}{texto.split(fim)[1]}"


def gerar():
    alvo = RAIZ / "RELATORIO_EXECUCAO.md"
    texto = alvo.read_text(encoding="utf-8")
    for fase in (*FASES, "triagem"):
        arquivos = sorted((RAIZ / "resultados").glob(f"{fase}_2*.csv"))
        if not arquivos:
            continue
        linhas = ler(arquivos[-1])  # execução mais recente da fase
        tabela = f"Fonte: `resultados/{arquivos[-1].name}`\n\n{sintetizar(linhas)}\n\n"
        tabela += consistencia(linhas) if fase.endswith("repeticoes") else detalhar(linhas)
        texto = substituir(texto, fase, tabela)
        print(f"Atualizado: {fase} ({arquivos[-1].name})")
    alvo.write_text(texto, encoding="utf-8")
