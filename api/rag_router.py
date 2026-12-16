"""Routes /v1/rag : poser une question, réingérer, consulter l'état de l'index."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from rag.schemas import RagAnswer

router = APIRouter(prefix="/v1/rag", tags=["rag"])


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    k: int = Field(default=4, ge=1, le=10)
    tp: str | None = Field(default=None, pattern=r"^TP\d+$")


class AskResponse(BaseModel):
    answer: RagAnswer
    sources: list[dict]
    llm_appele: bool
    citations_rejetees: int = 0
    latence_s: float | None = None


def pipeline(request: Request):
    rag = getattr(request.app.state, "rag", None)
    if rag is None:
        raise HTTPException(status_code=503, detail="RAG non initialisé")
    return rag


@router.post("/ask", response_model=AskResponse)
def ask(req: AskRequest, request: Request) -> AskResponse:
    rag = pipeline(request)
    r = rag.ask(req.question, k=req.k, tp=req.tp)
    sources = [{"source": h["source"], "section": h["section"], "score": round(h["score"], 2)} for h in r["hits"]]
    return AskResponse(answer=r["answer"], sources=sources, llm_appele=r["llm_appele"], citations_rejetees=r.get("citations_rejetees", 0), latence_s=r.get("latence_s"))


@router.post("/ingest")
def ingest(request: Request) -> dict:
    rag = pipeline(request)
    from rag.ingest import ingerer
    bilan = ingerer(col=rag.retriever.col, emb=rag.retriever.emb)
    return {"fichiers": bilan, "total": rag.retriever.col.count()}


@router.get("/stats")
def stats(request: Request) -> dict:
    rag = pipeline(request)
    col = rag.retriever.col
    return {"collection": col.name, "chunks": col.count(), "modele_llm": rag.llm.config.model,
            "local": rag.llm.config.is_local}


@router.get("/evaluation")
def evaluation(request: Request) -> dict:
    """Mesure la recherche et compare les scores au seuil en service."""
    rag = pipeline(request)
    from rag.eval import charger, evaluer_recherche
    from rag.generate import SEUIL_PERTINENCE

    return {**evaluer_recherche(rag.retriever, charger()), "seuil": SEUIL_PERTINENCE}
