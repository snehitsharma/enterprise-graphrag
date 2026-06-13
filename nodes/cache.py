import json
import uuid
from qdrant_client.models import PointStruct
from db import embed, qdrant
from config import CACHE_SIMILARITY_THRESHOLD
from state import State
from conversation_memory import resolve_query


def cache_check_node(state: State) -> State:
    query = state["query"]
    query_vector = embed(query)

    results = qdrant.search(
        collection_name="cache",
        query_vector=query_vector,
        limit=1,
        with_payload=True,
    )

    # high similarity — cache hit, return immediately
    if results and results[0].score >= CACHE_SIMILARITY_THRESHOLD:
        print(f"Cache hit — similarity: {results[0].score:.3f}")
        return {
            **state,
            "query_vector":    query_vector,
            "cache_hit":       True,
            "cached_response": results[0].payload.get("answer", "")
        }

    # low similarity — use past query as context to resolve current query
    if results and results[0].score >= 0.75:
        past_context = results[0].payload.get("query", "")
        resolved_query = resolve_query(query, [{"role": "user", "content": past_context}])
    else:
        resolved_query = query

    return {
        **state,
        "query_vector":    query_vector,
        "query":           resolved_query,
        "cache_hit":       False,
        "cached_response": None
    }


def cache_write_node(state: State) -> State:
    query_vector = state["query_vector"]
    answer       = state.get("answer", "")

    if not answer:
        return {**state, "response_cached": False}

    qdrant.upsert(
        collection_name="cache",
        points=[
            PointStruct(
                id=str(uuid.uuid4()),
                vector=query_vector,
                payload={
                    "query":  state["query"],
                    "answer": answer,
                }
            )
        ]
    )

    return {**state, "response_cached": True}