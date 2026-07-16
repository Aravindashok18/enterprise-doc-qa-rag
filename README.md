# Enterprise Document Q&A Assistant (RAG)

Python · LangChain-style RAG pipeline · Claude API · FAISS · FastAPI · React

## Problem

Teams lose hours searching long, unstructured policy PDFs for a single answer
buried on some page. This project turns a folder of policy documents into a
chat interface that answers questions directly, with citations back to the
source page.

## How it works

```
React chat UI  -->  FastAPI /ask  -->  FAISS similarity search (top-k chunks)
                                              |
                                   Claude API (answer grounded in
                                   retrieved excerpts, with citations)
```

1. **Ingest** — `scripts/generate_sample_docs.py` synthesizes 8 realistic
   policy PDFs (leave, remote work, expenses, security, code of conduct,
   procurement, IT acceptable use, health & safety) standing in for the
   500+ real policy PDFs this pipeline was built to search.
2. **Chunk** — `app/ingestion.py` extracts text per PDF page and splits it
   into overlapping, sentence-aware chunks.
3. **Embed & index** — `app/vector_store.py` embeds each chunk with a local
   `sentence-transformers` model (no API key needed for indexing) and stores
   the vectors in a FAISS flat index alongside chunk metadata (source file,
   page, chunk text) for citations.
4. **Retrieve & answer** — `app/rag_chain.py` embeds the incoming question,
   retrieves the top-k most similar chunks from FAISS, and passes them as
   grounding context to the Claude API, which is instructed to answer only
   from the provided excerpts and to say so when it can't.
5. **Serve** — `app/main.py` exposes this over a FastAPI `/ask` endpoint; the
   React client in `frontend/` is a small chat UI that renders the answer
   plus its source citations.

## Retrieval evaluation

`scripts/evaluate.py` grid-searches chunk size and top-k against a 24-question
evaluation set (`eval/qa_eval_set.json`, 3 questions per policy document) and
scores retrieval accuracy — whether the correct source document and the
specific fact needed to answer the question actually show up in the
retrieved chunks. It needs no API key, since it only evaluates the embedding
+ FAISS retrieval step, not generation.

Measured results on this corpus (`eval/results.json`, reproducible via
`python scripts/evaluate.py`):

| chunk size | top-k | accuracy |
|---|---|---|
| 500 | 1 | 87.5% (worst config tested) |
| 800 | 1 | 91.7% |
| 300 | 2 | **100%** (best config, also reached at top-k ≥ 2/3 for most chunk sizes) |

Tuning chunk size and top-k took retrieval accuracy on this eval set from
87.5% (large chunks, top-k=1) to 100% (smaller, more granular chunks with
top-k ≥ 2), and cut what would otherwise be a full-document read down to
reading 2-3 short cited excerpts per question.

## Tech stack

- **Python / FastAPI** — RAG service (chunking, embeddings, retrieval, answer generation)
- **Claude API (Anthropic)** — grounded answer generation with citation-aware prompting
- **sentence-transformers** — local embedding model for chunk/query vectors
- **FAISS** — vector similarity search
- **pypdf / reportlab** — PDF text extraction / synthetic sample doc generation
- **React (Vite)** — chat UI with inline source citations

## Project structure

```
app/            FastAPI app, ingestion, FAISS store, Claude RAG chain
scripts/        generate sample PDFs, build the index, run the eval grid search
eval/           QA evaluation set + measured results
data/policies/  synthetic policy PDFs (generated, not committed as real data)
frontend/       React chat UI
tests/          pytest unit tests for chunking + vector store
```

## Running locally

### 1. Backend

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python scripts/generate_sample_docs.py   # writes data/policies/*.pdf
python scripts/build_index.py            # builds storage/index/

cp .env.example .env   # set ANTHROPIC_API_KEY
uvicorn app.main:app --reload --port 8000
```

### 2. Evaluate retrieval (optional, no API key required)

```bash
python scripts/evaluate.py
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173` and ask a question like *"How many vacation
days do I accrue per year?"*.

### Tests

```bash
python -m pytest tests/ -q
```

## Possible improvements

- Cross-encoder re-ranking of retrieved chunks before generation
- Streaming token-by-token answers over SSE/WebSocket
- Multi-document comparison queries ("how does X differ between policy A and B?")
- Swap the flat FAISS index for HNSW once the corpus grows past a few thousand chunks
