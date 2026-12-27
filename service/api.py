from __future__ import annotations

from functools import lru_cache
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from retrieval.hybrid_graphrag import HybridGraphRAGEngine
from retrieval.kg_quality_evaluator import evaluate_kg_quality

app = FastAPI(
    title="Capital Markets FIBO Dual-KG API",
    version="1.0.0",
    description="Deterministic FIBO Knowledge Graph service exposing multi-layer UBO traces, group exposure, Hybrid GraphRAG search, and KG quality/freshness health.",
)


@lru_cache(maxsize=1)
def get_engine() -> HybridGraphRAGEngine:
    return HybridGraphRAGEngine()


class HybridSearchRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)
    top_k: int = Field(default=3, ge=1, le=10)


class HybridSearchResponse(BaseModel):
    engine: str
    seeds: dict[str, list[str]]
    vector_seed_count: int
    graph_facts: list[str]
    citations: list[str]
    context_text: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "capital-markets-fibo-dual-kg", "version": "1.0.0"}


@app.get("/v1/ubo-trace/{entity_id}")
def ubo_trace(entity_id: str, max_depth: int = Query(default=5, ge=1, le=6)) -> dict[str, Any]:
    try:
        return get_engine().trace_ubo_for_entity(entity_id=entity_id, max_depth=max_depth)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/v1/group-exposure")
def group_exposure(include_audit: bool = Query(default=False)) -> dict[str, Any]:
    rows = get_engine().get_group_exposure(include_audit=include_audit)
    return {
        "include_audit": include_audit,
        "group_count": len(rows),
        "groups": rows,
    }


@app.post("/v1/hybrid-search", response_model=HybridSearchResponse)
def hybrid_search(payload: HybridSearchRequest) -> HybridSearchResponse:
    res = get_engine().query(question=payload.question, top_k=payload.top_k)
    return HybridSearchResponse(**res)


@app.get("/v1/kg-health")
def kg_health() -> dict[str, Any]:
    return evaluate_kg_quality(write_report=False)