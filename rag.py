"""
Motor de recuperação (RAG leve) usado pelo assistente.

Não usa embeddings pagos: indexa os documentos com TF-IDF (scikit-learn),
que roda 100% local e de graça. Isso é suficiente pra uma base de
conhecimento pequena/média (FAQ, políticas, manual de produto) — o tipo
de coisa que um cliente pequeno de e-commerce/serviço realmente tem,
desde que os documentos já venham organizados em perguntas e respostas
(### Pergunta), que é como qualquer FAQ real costuma ser escrito.
"""
from pathlib import Path

# palavras funcionais em português que só adicionam ruído na comparação
# por similaridade (o sklearn só traz stopwords em inglês por padrão)
STOPWORDS_PT = [
    "de", "da", "do", "das", "dos", "em", "um", "uma", "uns", "umas", "e",
    "é", "que", "para", "pra", "por", "com", "sem", "no", "na", "nos",
    "nas", "ao", "aos", "se", "sua", "seu", "suas", "seus", "como", "mais",
    "mas", "ou", "o", "a", "os", "as", "meu", "minha", "meus", "minhas",
    "isso", "esse", "essa", "este", "esta", "qual", "quais", "depois",
    "posso", "faco", "fazer", "vocês", "voces", "eu", "me", "minha",
    "tem", "têm", "ter", "há",
]


def load_documents(folder: str) -> list[dict]:
    docs = []
    for path in sorted(Path(folder).glob("*.md")):
        docs.append({"source": path.name, "text": path.read_text(encoding="utf-8")})
    return docs


def chunk_documents(docs: list[dict]) -> list[dict]:
    """Um chunk por pergunta (### ...), prefixado com a categoria (## ...)
    a que pertence — dá contexto extra pra busca sem misturar assuntos."""
    chunks = []
    for doc in docs:
        categoria = ""
        pergunta = ""
        corpo: list[str] = []

        def flush():
            texto = "\n".join(filter(None, [categoria, pergunta] + corpo)).strip()
            if texto:
                chunks.append({"source": doc["source"], "text": texto})

        for line in doc["text"].splitlines():
            if line.startswith("### "):
                flush()
                pergunta, corpo = line, []
            elif line.startswith("## "):
                flush()
                categoria, pergunta, corpo = line, "", []
            elif line.startswith("# "):
                continue
            else:
                corpo.append(line)
        flush()
    return chunks


class Retriever:
    def __init__(self, chunks: list[dict]):
        # scikit-learn só é importado aqui: assim o build_demo.py usa o chunking deste
        # módulo sem precisar da biblioteca instalada.
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            strip_accents="unicode", stop_words=STOPWORDS_PT, ngram_range=(1, 2)
        )
        self.matrix = self.vectorizer.fit_transform([c["text"] for c in chunks])

    def search(self, query: str, k: int = 3) -> list[dict]:
        from sklearn.metrics.pairwise import cosine_similarity

        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.matrix)[0]
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        return [
            {**self.chunks[i], "score": round(float(scores[i]), 3)}
            for i in ranked[:k]
            if scores[i] > 0
        ]
