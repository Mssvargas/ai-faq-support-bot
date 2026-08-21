# Assistente de Suporte com IA (RAG leve)

Chatbot que responde perguntas de clientes com base nos documentos reais
do negócio (FAQ, políticas de troca/entrega, manual de produto) — em vez
de inventar respostas. Continuação do projeto 01: mesma loja fictícia,
agora com suporte automatizado.

## O problema que isso resolve

Essa é hoje a categoria que **mais cresce** em plataformas freelance:
clientes querem um bot que responda dúvidas de suporte automaticamente,
usando o conteúdo deles (não um chatbot genérico que "alucina" resposta).
Isso serve pra e-commerce, SaaS, clínicas, escritórios — qualquer negócio
com um FAQ ou política de atendimento.

## Como funciona

1. **Indexação (`rag.py`)** — lê os documentos em `sample_docs/`, quebra
   em pedaços menores e indexa com TF-IDF (scikit-learn). Não depende de
   nenhuma API paga para essa parte — roda 100% local.
2. **Resposta (`app.py`)** — quando o cliente pergunta algo, o sistema
   busca os trechos mais relevantes dos documentos e manda pro Claude
   (Anthropic) junto com a pergunta, instruindo o modelo a responder
   *apenas* com base nesse contexto (e admitir quando não sabe).
3. **Interface (`static/index.html`)** — chat simples, sem framework.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env        # cole sua chave da Anthropic no .env
uvicorn app:app --reload
```

Abra http://127.0.0.1:8000

Chave de API grátis/paga em: https://console.anthropic.com

## Adaptar para um cliente real

Troque os arquivos dentro de `sample_docs/` pelos documentos do cliente
(FAQ, políticas, manual). Nenhuma outra mudança é necessária — a indexação
e o prompt já generalizam.

## Stack

Python, FastAPI, scikit-learn (TF-IDF), Anthropic API (Claude Haiku).

## Como usar isso no perfil freelancer

- Grave um GIF curto perguntando 2-3 coisas no chat e mostrando a resposta
  citando a fonte.
- Descrição sugerida: *"Construo assistentes de suporte com IA treinados
  no conteúdo do seu negócio — sem alucinação, com fonte citada."*
- Esse é o tipo de projeto que mapeia direto pra vagas de "AI chatbot",
  "customer support automation" e "AI integration" no Upwork.
