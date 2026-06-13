from typing import TypedDict, Optional
from dataclasses import dataclass

@dataclass

class Document:

    id:str
    content:str
    source:str
    metadata:dict

@dataclass

class Chunk:
    id:str
    content:str
    source:str
    metadata:dict

class State(TypedDict):

    #entry
    query:str
    query_vector: Optional[list[float]]

    messages: list[dict]  #conversation memory

    cache_hit: bool
    cached_response: Optional[str]

    #guardrails
    is_safe: bool
    blocked_reason: Optional[str]
    output_safe: bool

    #Routing
    sources: list[str]  ## ["confluence"] or ["slack", "notion"] etc

    #retrieval
    raw_documents: list[Document] #fetched raw from source nodes
    retrieved_chunks: list[Chunk] #after hybrid search
    reranked_chunks: list[Chunk] #after cross encoder reranking

    #Context_window
    context: str
    context_tokens: int

    #generation
    answer: Optional[str]
    citations: list[str]
    retry_count: int

    #output
    response_cached: bool     # did we write to Redis after generation
