from clients import groq_client
from state import State
from config import LLM_MODEL, MAX_TOKENS

SYSTEM_PROMPT = """You are a helpful enterprise knowledge assistant.
Answer the user's question based strictly on the provided context.
If the answer is not in the context, say so clearly.
Cite your sources by referencing chunk numbers [1], [2], [3]."""


def generation_node(state: State) -> dict:
    query   = state["query"]
    context = state["context"]

    response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=MAX_TOKENS,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",   "content": f"Context:\n{context}\n\nQuestion: {query}"}
        ]
    )

    answer = response.choices[0].message.content

    citations = []
    for chunk in state.get("reranked_chunks", []):
        citations.append(f"{chunk['source']}: {chunk['metadata'].get('title', chunk['chunk_id'])}")

    return {
        "answer":    answer,
        "citations": citations,
    }