"""Interface de terminal. Uso: python -m assistente <comando>"""
import argparse
import sys

from . import config


def main(argv=None):
    ap = argparse.ArgumentParser(prog="assistente", description="Assistente sobre a Residência em TIC Unilab/BRISA")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("perguntar", help="faz uma pergunta")
    p.add_argument("pergunta")
    p.add_argument("--config", default=None, help="A ou B (padrão: a recomendada; antes dela, A)")
    p.add_argument("--rag", action="store_true")
    e = sub.add_parser("experimento", help="roda um conjunto de casos")
    e.add_argument("fase", choices=["basico", "intermediario", "repeticoes", "rag", "rag_repeticoes"])
    e.add_argument("--continuar", help="nome do resultado a retomar, sem extensão")
    sub.add_parser("ingerir", help="baixa e extrai o texto dos documentos")
    sub.add_parser("particionar", help="gera os trechos")
    sub.add_parser("indexar", help="gera os embeddings e o índice")
    sub.add_parser("conferir-gabarito", help="procura as evidências esperadas no texto do corpus")
    sub.add_parser("diagnosticar", help="mostra os scores de recuperação dos casos (calibração)")
    sub.add_parser("relatorio", help="atualiza as tabelas do relatório")
    f = sub.add_parser("demonstrar-falha", help="faz uma chamada real com chave inválida e mostra o encerramento")
    f.add_argument("--config", default="A")
    sub.add_parser("modelos", help="lista os modelos candidatos da triagem")
    t = sub.add_parser("triagem", help="(opcional) roda os 6 casos básicos em modelos candidatos")
    t.add_argument("--modelos", help="ids separados por vírgula (padrão: os marcados como ativos)")
    t.add_argument("--rag", action="store_true", help="usa a mesma recuperação para todos os modelos")
    a = ap.parse_args(argv)

    try:
        cfg = config.carregar()
        if a.cmd == "ingerir":
            from .ingestao import ingerir
            return 1 if ingerir() else 0
        if a.cmd == "particionar":
            from .particionamento import particionar_corpus
            t = particionar_corpus(cfg)
            print(f"{len(t)} trechos; média de {sum(len(x['texto']) for x in t) // max(len(t), 1)} caracteres.")
            return 0
        if a.cmd == "conferir-gabarito":
            from .experimentos import carregar_casos
            arquivos = [f for f in (config.RAIZ / "corpus" / "processado").glob("*.txt")]
            if not arquivos:
                raise FileNotFoundError("Rode antes: python -m assistente ingerir")
            corpus = " ".join(" ".join(f.read_text(encoding="utf-8").split()) for f in arquivos).lower()
            faltas = 0
            for c in carregar_casos()[0].values():
                ausentes = [x for x in c["evidencias"] if x.lower() not in corpus]
                faltas += len(ausentes)
                print(f"{c['id']}: {'CONFERIR, não achei ' + str(ausentes) if ausentes else 'ok'} | {c['referencia']}")
            for termo in ("transporte", "contratação"):
                print(f"Ocorrências de '{termo}' (casos C07/C08, leia os contextos): {corpus.count(termo)}")
            return 1 if faltas else 0
        if a.cmd == "relatorio":
            from .relatorio import gerar
            gerar()
            return 0

        if a.cmd == "modelos":
            from .triagem import listar
            print(listar())
            return 0
        if a.cmd == "triagem":
            from .triagem import rodar_triagem
            rodar_triagem(cfg, a.modelos.split(",") if a.modelos else None, a.rag)
            return 0
        if a.cmd == "demonstrar-falha":
            from .fluxo import executar, exibir
            from .provedores import criar_cliente
            falso = criar_cliente(cfg, chave="chave-invalida-de-demonstracao")
            r = executar(falso, cfg, config.obter(cfg, a.config), "Qual é o valor da bolsa?", caso="falha_demo")
            print(exibir(r))
            print("\nLinha do registro em registros/ (caso falha_demo).")
            return 0 if r["erro"] else 1

        from .provedores import criar_cliente
        cliente = criar_cliente(cfg)
        if a.cmd == "indexar":
            from .indice import indexar
            from .particionamento import particionar_corpus
            indexar(cfg, cliente, particionar_corpus(cfg))
        elif a.cmd == "perguntar":
            from .fluxo import executar, exibir
            conf = config.obter(cfg, a.config or cfg.get("configuracao_recomendada") or "A")
            r = executar(cliente, cfg, conf, a.pergunta, a.rag)
            print(exibir(r))
            return 1 if r["erro"] else 0
        elif a.cmd == "experimento":
            from .experimentos import rodar
            rodar(cfg, cliente, a.fase, a.continuar)
        elif a.cmd == "diagnosticar":
            from .experimentos import carregar_casos
            from .indice import Recuperador
            rec = Recuperador(cfg, cliente)
            for c in carregar_casos()[0].values():
                notas = rec.pontuar(c["pergunta"])[:3]
                print(c["id"], c["tipo"], " ".join(f"{t['id']}={s:.3f}" for t, s in notas))
        return 0
    except Exception as erro:  # encerramento controlado
        from .registros import limpar, registrar
        categoria = getattr(erro, "categoria", type(erro).__name__)
        registrar({"evento": "falha", "comando": a.cmd, "erro": f"{categoria}: {limpar(erro)[:300]}"})
        print(f"Não foi possível concluir ({categoria}): {limpar(erro)[:300]}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
