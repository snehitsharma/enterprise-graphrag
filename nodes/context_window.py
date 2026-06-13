import tiktoken
from state import State
from config import MAX_CONTEXT_TOKENS

encoding = tiktoken.get_encoding("cl100k_base")

def count_tokens(text: str) -> int:
    return len(encoding.encode(text))


def context_window_node(state: State) -> dict:
    query  = state["query"]
    chunks = state["reranked_chunks"]

    # build context from reranked chunks
    chunk_texts = []
    for i, chunk in enumerate(chunks):
        chunk_texts.append(
            f"[{i+1}] Source: {chunk['source']}\n{chunk['content']}"
        )

    context = "\n\n".join(chunk_texts)
    total_tokens = count_tokens(context) + count_tokens(query)

    # trim chunks if over limit — drop lowest ranked first
    while total_tokens > MAX_CONTEXT_TOKENS and chunk_texts:
        chunk_texts.pop()
        context = "\n\n".join(chunk_texts)
        total_tokens = count_tokens(context) + count_tokens(query)

    return {
        "context":        context,
        "context_tokens": total_tokens,
    }