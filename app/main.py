from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import AskRequest, AskResponse
from app.rag_chain import RagChain
from app.vector_store import FaissIndex

state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    index_path = settings.index_dir / "index.faiss"
    if index_path.exists():
        state["index"] = FaissIndex.load(settings.index_dir, settings.embedding_model)
    else:
        state["index"] = None
    yield
    state.clear()


app = FastAPI(title="Enterprise Document Q&A Assistant", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "index_loaded": state.get("index") is not None}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    index = state.get("index")
    if index is None:
        raise HTTPException(
            status_code=503,
            detail="No index built yet. Run scripts/build_index.py first.",
        )
    if not settings.anthropic_api_key:
        raise HTTPException(
            status_code=503,
            detail="ANTHROPIC_API_KEY is not set. Add it to .env to enable answers.",
        )
    chain = RagChain(index)
    return chain.ask(request.question, request.top_k)
