from pydantic import BaseModel
from typing import Optional

class queryRequest(BaseModel):
    query:str
    session_id: Optional[str] = None 

class queryResponse(BaseModel):
    answer:str
    citations: list[str]
    session_id: str
    cache_hit: bool
    context_tokens: int


class DocumentModel(BaseModel):
    id: str
    content: str
    source: str                         # "confluence" | "notion" | "slack"
    metadata: dict

class ConfluenceWebhook(BaseModel):
    page_id: str
    title: str
    content: str
    url: str
    author: str
    timestamp: str
    event: str                          # "page_created" | "page_updated"


class NotionWebhook(BaseModel):
    page_id: str
    title: str
    content: str
    url: str
    author: str
    timestamp: str
    event: str                          # "page_created" | "page_updated"


class SlackWebhook(BaseModel):
    message_id: str
    content: str
    channel: str
    author: str
    timestamp: str
    thread_id: Optional[str] = None     # if message is part of a thread
    event: str                          # "message_posted" | "message_updated"


# ─── Error Model ─────────────────────────────────────────────────
class ErrorResponse(BaseModel):
    error: str
    blocked_reason: Optional[str] = None