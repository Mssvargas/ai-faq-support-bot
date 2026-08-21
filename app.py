"""
Assistente de suporte com IA, treinado nos documentos de um cliente
(FAQ, políticas de troca/entrega, etc).

Uso: uvicorn app:app --reload
Depois abra http://127.0.0.1:8000
"""
import os

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rag import Retriever, chunk_documents, load_documents

load_dotenv()

DOCS_FOLDER = "sample_docs"
MODEL = "claude-haiku-4-5-20251001"

app = FastAPI(title="Assistente de Suporte com IA")
app.mount("/static", StaticFiles(directory="static"), name="static")

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
docs = load_documents(DOCS_FOLDER)
retriever = Retriever(chunk_documents(docs))


class Pergunta(BaseModel):
    question: str


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.post("/ask")
def ask(payload: Pergunta):
    trechos = retriever.search(payload.question, k=3)
    contexto = "\n\n---\n\n".join(t["text"] for t in trechos)

    system = (
        "Você é o assistente de suporte de uma loja de roupas online. "
        "Responda a pergunta do cliente APENAS com base no contexto abaixo. "
        "Se a resposta não estiver no contexto, diga que vai encaminhar "
        "pra um atendente humano. Seja breve e direto.\n\n"
        f"Contexto:\n{contexto}"
    )

    resposta = client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=system,
        messages=[{"role": "user", "content": payload.question}],
    )

    return {
        "answer": resposta.content[0].text,
        "sources": [{"source": t["source"], "score": t["score"]} for t in trechos],
    }
