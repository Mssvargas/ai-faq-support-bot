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
   busca os trechos mais relevantes dos documentos e manda pra IA
   (Groq primeiro, Gemini como reserva se a Groq falhar ou não tiver
   chave) junto com a pergunta, instruindo o modelo a responder
   *apenas* com base nesse contexto (e admitir quando não sabe).
3. **Interface (`static/index.html`)** — chat simples, sem framework, com
   botão de nova conversa e modo escuro.
4. **Histórico (`conversas.jsonl` + `/admin`)** — toda pergunta/resposta
   é gravada num arquivo local. A dona do negócio revisa em
   `/admin` (protegido por usuário/senha); o cliente nunca vê o
   histórico de ninguém, só a própria conversa enquanto acontece na tela.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env        # cole sua chave da Groq/Gemini e defina ADMIN_USER/ADMIN_PASSWORD
uvicorn app:app --reload
```

Abra <http://127.0.0.1:8000> (chat) e <http://127.0.0.1:8000/admin> (histórico, pede login).

Basta uma das duas chaves de IA pra funcionar (as duas têm plano gratuito):
- Groq: <https://console.groq.com/keys>
- Gemini: <https://aistudio.google.com/apikey>

## Demonstração sem servidor (`demo.html`)

Para o portfólio, `python build_demo.py` gera `demo.html`: o mesmo chat, funcionando só
no navegador, sem servidor e sem chave de API. A página embute os trechos de
`sample_docs/` e roda a mesma busca TF-IDF do `rag.py`, reescrita em JavaScript. Ela
responde com o trecho que trata da pergunta, cita a fonte e diz quando não encontra a
resposta. Na versão com servidor, a IA redige a resposta a partir desses trechos.

Rode o `build_demo.py` de novo sempre que mudar `static/index.html` ou os documentos.

## Publicar online (Render)

O projeto já vem com `render.yaml` pronto (Render lê esse arquivo
sozinho — é o formato "Blueprint"):

1. Crie uma conta grátis em <https://render.com> (dá pra entrar direto
   com GitHub).
2. **New +** → **Blueprint** → selecione o repositório
   `ai-faq-support-bot`.
3. O Render lê o `render.yaml` e já propõe o serviço certo — só peça
   pra criar.
4. Ele vai pedir os 4 valores que ficaram marcados como secretos:
   `GROQ_API_KEY`, `GEMINI_API_KEY` (opcional), `ADMIN_USER` e
   `ADMIN_PASSWORD` — cole os mesmos que você usa no `.env` local.
5. Deploy automático. A URL pública fica em algo como
   `https://ai-support-bot.onrender.com`.

No plano gratuito o serviço "dorme" depois de ~15 min sem acesso, e a
primeira visita depois disso demora uns 20-30s pra acordar — normal
pra portfólio, não recomendado pra produção real sem upgrade de plano.

## Adaptar para um cliente real

Troque os arquivos dentro de `sample_docs/` pelos documentos do cliente
(FAQ, políticas, manual). Nenhuma outra mudança é necessária — a indexação
e o prompt já generalizam.

## Stack

Python, FastAPI, scikit-learn (TF-IDF), Groq + Gemini (APIs gratuitas).

## Como usar isso no perfil freelancer

- Grave um GIF curto perguntando 2-3 coisas no chat e mostrando a resposta
  citando a fonte.
- Descrição sugerida: *"Construo assistentes de suporte com IA treinados
  no conteúdo do seu negócio — sem alucinação, com fonte citada."*
- Esse é o tipo de projeto que mapeia direto pra vagas de "AI chatbot",
  "customer support automation" e "AI integration" no Upwork.

## Identidade visual e contato

As telas seguem o design system da **Argúcia Dados e Decisões**: latão como única cor de
destaque, fonte Inter e o logo da marca. O tema claro é o padrão; o botão no topo troca para o
escuro, e o outro botão volta ao portfólio no site.

- Site: <https://arguciadados.com.br>
- WhatsApp: [(54) 99115-6533](https://wa.me/5554991156533)
- E-mail: <contato@arguciadados.com.br>
- LinkedIn: <https://linkedin.com/in/marlonssv>
- GitHub: <https://github.com/Mssvargas>
