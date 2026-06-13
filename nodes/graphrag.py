from state import State
from graphrag import extract_query_entities, query_graph


def graphrag_node(state: State) -> dict:
    query = state["query"]  # already resolved by memory_load_node

    entities = extract_query_entities(query)

    if not entities:
        return {"raw_documents": []}

    chunk_refs = query_graph(entities)
    return {"raw_documents": chunk_refs}

