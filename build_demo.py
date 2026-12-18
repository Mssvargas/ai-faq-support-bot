"""
Gera demo.html: o chat funcionando só no navegador, para o portfólio.

Não precisa de servidor nem de chave de API. Embute os trechos de sample_docs/ no
static/index.html; a página então roda a mesma busca TF-IDF do rag.py (reescrita em
JavaScript) e responde com o trecho encontrado, citando a fonte. A versão com servidor
(app.py) continua igual: lá a IA redige a resposta a partir desses trechos.

Uso: python build_demo.py
"""
import json
from pathlib import Path

from rag import STOPWORDS_PT, chunk_documents, load_documents

MARCADOR = "/*__DEMO_DATA__*/"


def main() -> None:
    chunks = chunk_documents(load_documents("sample_docs"))
    dados = json.dumps({"chunks": chunks, "stopwords": STOPWORDS_PT}, ensure_ascii=False)
    dados = dados.replace("</", "<\\/")  # nunca fechar a tag <script> por acidente
    html = Path("static/index.html").read_text(encoding="utf-8")
    if html.count(MARCADOR) != 1:
        raise SystemExit(f"marcador {MARCADOR} não encontrado em static/index.html")
    Path("demo.html").write_text(html.replace(MARCADOR, f"window.DEMO = {dados};"), encoding="utf-8")
    print(f"demo.html gerado com {len(chunks)} trechos")


if __name__ == "__main__":
    main()
