from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from graph import rag_graph
from db import init_qdrant

app = FastAPI(title="GraphRAG API")


# ─── Request/Response Models ─────────────────────────────────────

class QueryRequest(BaseModel):
    query: str


class QueryResponse(BaseModel):
    answer:          str
    citations:       list[str]
    cache_hit:       bool
    response_cached: bool


# ─── Startup ─────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    init_qdrant()
    print("Qdrant collections initialized")


# ─── Routes ──────────────────────────────────────────────────────

@app.post("/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    initial_state = {
        "query":           request.query,
        "messages":        [],
        "cache_hit":       False,
        "cached_response": None,
        "is_safe":         True,
        "blocked_reason":  None,
        "output_safe":     True,
        "raw_documents":   [],
        "retrieved_chunks":[],
        "reranked_chunks": [],
        "context":         "",
        "context_tokens":  0,
        "answer":          None,
        "citations":       [],
        "retry_count":     0,
        "response_cached": False,
        "query_vector":    None,
    }

    result = await rag_graph.ainvoke(initial_state)

    # blocked by guardrails
    if not result.get("is_safe") or not result.get("output_safe"):
        raise HTTPException(
            status_code=400,
            detail=result.get("blocked_reason", "Query blocked by safety filters")
        )

    # no answer generated
    if not result.get("answer") and not result.get("cached_response"):
        raise HTTPException(status_code=404, detail="No answer found")

    return QueryResponse(
        answer=          result.get("cached_response") or result.get("answer", ""),
        citations=       result.get("citations", []),
        cache_hit=       result.get("cache_hit", False),
        response_cached= result.get("response_cached", False),
    )


@app.get("/health")
async def health():
    return {"status": "ok"}