from fastapi import APIRouter, Request, HTTPException
from models import ConfluenceWebhook, NotionWebhook, SlackWebhook
from ingest import ingest_document

router = APIRouter()


@router.post("/webhooks/confluence")
async def confluence_webhook(payload: ConfluenceWebhook):
    if payload.event not in ["page_created", "page_updated"]:
        return {"status": "ignored"}
    ingest_document(
        source="confluence",
        content=payload.content,
        metadata={
            "title": payload.title,
            "url": payload.url,
            "author": payload.author,
            "timestamp": payload.timestamp
        }
    )

    return {"status": "ok"}

@router.post("/webhooks/notion")
async def notion_webhook(payload: NotionWebhook):
    if payload.event not in ["page_created", "page_updated"]:
        return {"status": "ignored"}
    ingest_document(
        source="notion",
        content=payload.content,
        metadata={
            "title": payload.title,
            "url": payload.url,
            "author": payload.author,
            "timestamp": payload.timestamp
        }
    )

    return {"status": "ok"}

@router.post("/webhooks/slack")
async def slack_webhook(payload: SlackWebhook):
    if payload.event not in ["page_created", "page_Updated"]:
        return {"status":"ignored"}
    ingest_document(
        source="slack",
        content=payload.content,
        metadata={
            "title": payload.title,
            "url": payload.url,
            "author": payload.author,
            "timestamp": payload.timestamp
        }
    )

    return {"status": "ok"}
