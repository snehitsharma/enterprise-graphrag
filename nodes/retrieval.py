from qdrant_client.models import Filter, FieldCondition, MatchAny
from state import State
from db import embed, qdrant
from config import TOP_K, HYBRID_ALPHA, COLLECTIONS


def retrieval_node(State: State) ->dict:

    query = State["query"]
    chunk_refs = State["raw_documents"]

    query_vector = State["query_vector"]

    retrieved = []

    # group chunk_ids by source/collection
    source_to_ids = {}
    for ref in chunk_refs:
        source = ref["source"]
        if source not in source_to_ids:
            source_to_ids[source] = []
        source_to_ids[source].append(ref["chunk_id"])
 
    # hybrid search per collection — filtered to graph chunk IDs
    for source, chunk_ids in source_to_ids.items():
        results = qdrant.search(
            collection_name=source,
            query_vector=query_vector,
            query_filter=Filter(
                must=[
                    FieldCondition(
                        key="id",
                        match=MatchAny(any=chunk_ids)
                    )
                ]
            ),
            limit=TOP_K,
            with_payload=True,
        )
 
        for r in results:
            retrieved.append({
                "chunk_id": r.id,
                "content":  r.payload.get("content", ""),
                "source":   source,
                "score":    r.score,
                "metadata": {k: v for k, v in r.payload.items() if k != "content"}
            })
 
    return {"retrieved_chunks": retrieved}