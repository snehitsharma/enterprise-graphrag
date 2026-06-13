from sentence_transformers import CrossEncoder
from state import State
from config import TOP_N

# cross encoder runs locally — no API call
_model = None

def get_model():
    global _model
    if _model is None:
        _model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return _model


def reranker_node(state: State) -> dict:
    query = state["query"]
    chunks = state["retrieved_chunks"]

    if not chunks:
        return {"reranked_chunks": []}

    model = get_model()

    # score each chunk against the query
    pairs = [[query, chunk["content"]] for chunk in chunks]
    scores = model.predict(pairs)

    # attach scores and sort
    for chunk, score in zip(chunks, scores):
        chunk["rerank_score"] = float(score)

    reranked = sorted(chunks, key=lambda x: x["rerank_score"], reverse=True)

    # keep top N
    return {"reranked_chunks": reranked[:TOP_N]}