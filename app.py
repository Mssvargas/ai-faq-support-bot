"""
Assistente de suporte com IA, treinado nos documentos de um cliente
(FAQ, políticas de troca/entrega, etc).

Usa APIs gratuitas: tenta Groq primeiro (teto diário maior) e cai pra
Gemini se a Groq falhar ou não tiver chave configurada. Sem custo pra
rodar ou demonstrar.

Uso: uvicorn app:app --reload
Depois abra http://127.0.0.1:8000
"""
import json
import os
import secrets
from datetime import datetime

import requests
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rag import Retriever, chunk_documents, load_documents

load_dotenv()

DOCS_FOLDER = "sample_docs"
HISTORICO = "conversas.jsonl"
ADMIN_TEMPLATE = "admin_template.html"
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

app = FastAPI(title="Assistente de Suporte com IA")
app.mount("/static", StaticFiles(directory="static"), name="static")

security = HTTPBasic()


def exigir_admin(credentials: HTTPBasicCredentials = Depends(security)) -> None:
    """Protege /admin com usuário/senha (HTTP Basic). Configure
    ADMIN_USER e ADMIN_PASSWORD no .env — sem isso, o acesso fica
    bloqueado (não existe senha padrão)."""
    usuario_ok = os.environ.get("ADMIN_USER", "")
    senha_ok = os.environ.get("ADMIN_PASSWORD", "")
    confere = usuario_ok and senha_ok and secrets.compare_digest(
        credentials.username, usuario_ok
    ) and secrets.compare_digest(credentials.password, senha_ok)
    if not confere:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos",
            headers={"WWW-Authenticate": "Basic"},
        )

docs = load_documents(DOCS_FOLDER)
retriever = Retriever(chunk_documents(docs))


class Pergunta(BaseModel):
    question: str


def ask_groq(system: str, question: str) -> str | None:
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return None
    resp = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}"},
        json={
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
            "max_completion_tokens": 300,
            "temperature": 0.3,
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def ask_gemini(system: str, question: str) -> str | None:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    resp = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        headers={"x-goog-api-key": key},
        json={
            "contents": [{"role": "user", "parts": [{"text": question}]}],
            "systemInstruction": {"parts": [{"text": system}]},
            "generationConfig": {"maxOutputTokens": 300, "temperature": 0.3},
        },
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()


def ask_ai(system: str, question: str) -> tuple[str, str]:
    """Tenta Groq primeiro (teto diário bem maior), Gemini como reserva."""
    for nome, fn in [("groq", ask_groq), ("gemini", ask_gemini)]:
        try:
            texto = fn(system, question)
            if texto:
                return texto, nome
        except requests.RequestException:
            continue
    return (
        "Nenhuma IA disponível no momento. Configure GROQ_API_KEY ou "
        "GEMINI_API_KEY no .env (ambas têm plano gratuito).",
        "nenhum",
    )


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

    resposta, provedor = ask_ai(system, payload.question)
    fontes = [{"source": t["source"], "score": t["score"]} for t in trechos]

    registrar_conversa(payload.question, resposta, fontes, provedor)

    return {"answer": resposta, "sources": fontes, "provedor": provedor}


@app.get("/admin", response_class=HTMLResponse)
def admin(_: None = Depends(exigir_admin)):
    conversas = []
    if os.path.exists(HISTORICO):
        with open(HISTORICO, encoding="utf-8") as f:
            conversas = [json.loads(linha) for linha in f if linha.strip()]

    with open(ADMIN_TEMPLATE, encoding="utf-8") as f:
        template = f.read()
    html = template.replace("__CONVERSAS__", json.dumps(conversas, ensure_ascii=False))
    return HTMLResponse(html)


def registrar_conversa(pergunta: str, resposta: str, fontes: list[dict], provedor: str) -> None:
    """Grava cada pergunta/resposta num arquivo local, uma por linha (JSONL),
    pra dona da loja poder revisar depois o que os clientes perguntaram."""
    linha = {
        "quando": datetime.now().isoformat(timespec="seconds"),
        "pergunta": pergunta,
        "resposta": resposta,
        "fontes": fontes,
        "provedor": provedor,
    }
    with open(HISTORICO, "a", encoding="utf-8") as f:
        f.write(json.dumps(linha, ensure_ascii=False) + "\n")
