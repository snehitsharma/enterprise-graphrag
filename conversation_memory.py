import json
from clients import groq_client
from config import EXTRACTION_MODEL


def resolve_query(query: str, messages: list[dict]) -> str:
    """
    Takes the current query and conversation history.
    If query is self-contained, returns as is.
    If query is ambiguous, rewrites it into a self-contained query
    using conversation context.

    Returns a resolved query string ready for graphrag.
    """
    if not messages:
        return query

    # build conversation summary from last 4 turns
    recent = messages[-4:] if len(messages) > 4 else messages
    history = "\n".join([
        f"{m.get('role', 'user').capitalize()}: {m.get('content', '')}"
        for m in recent
    ])

    response = groq_client.chat.completions.create(
        model=EXTRACTION_MODEL,
        messages=[{
            "role": "user",
            "content": f"""You are a query resolver for a RAG system.

Given a conversation history and a current query, determine:
1. Is the current query self-contained and clear on its own?
2. If not, rewrite it into a fully self-contained query using context from history.

Conversation history:
{history}

Current query: {query}

Return JSON only:
{{
    "self_contained": true/false,
    "resolved_query": "rewritten query if not self contained, original query if self contained"
}}"""
        }],
        response_format={{"type": "json_object"}}
    )

    result = json.loads(response.choices[0].message.content)
    return result.get("resolved_query", query)