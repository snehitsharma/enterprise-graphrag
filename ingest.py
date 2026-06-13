import uuid
import os
from qdrant_client.models import PointStruct
from atlassian import confluence
from notion_client import Client
from slack_sdk import WebClient
from db import qdrant, embed
from chunking import chunk
from graphrag import extract_and_store_graph


def ingest_document(source:str, content:str, metadata: dict):
    
    chunks = chunk(source, content)
    points = []

    for chunk in chunks:
        chunk_id = str(uuid.uuid4())
        vector = embed(chunk)
        
        
        points.append(
            PointStruct(
                id= chunk_id,
                vector = vector,
                payload={
                    "content":chunk,
                    "source":source,
                    **metadata
                }
            )
        )
        extract_and_store_graph(chunk, metadata, chunk_id)

    qdrant.upsert(
        collection_name= source,
        points = points
    )
    print(f"Ingested {len(chunks)} chunks into {source}: {metadata.get('title', 'untitled')}")

    


def ingest_batch(source: str, documents: list[dict]):
    for doc in documents:
        ingest_document(
            source=source,
            content=doc["content"],
            metadata=doc["metadata"]
        )


def ingest_confluence():
    Confluence = confluence(
        url=os.getenv("CONFLUENCE_URL"),
        username=os.getenv("CONFLUENCE_USER"),
        password=os.getenv("CONFLUENCE_API_KEY")
    )

    pages = Confluence.get_all_pages_from_space(
        space=os.getenv("CONFLUENCE_SPACE"),
        start=0,
        limit=50
    )
    for page in pages:
        content = Confluence.get_page_by_id(
            page["id"],
            expand="body.storage"
        )
        ingest_document(
            source="confluence",
            content=content["body"]["storage"]["value"],
            metadata={
                "title": page["title"],
                "url": page["_links"]["webui"],
                "author": page["history"]["createdBy"]["displayName"],
                "timestamp": page["history"]["createdDate"]
            }
        )

def ingest_notion():
    notion = Client(auth=os.getenv("NOTION_API_KEY"))

    pages = notion.search(
        filter={"property": "object", "value": "page"}
    )

    for page in pages["results"]:
        blocks = notion.blocks.children.list(page["id"])
        content = " ".join([
            block["paragraph"]["rich_text"][0]["text"]["content"]
            for block in blocks["results"]
            if block["type"] == "paragraph"
            and block["paragraph"]["rich_text"]
        ])

        ingest_document(
            source="notion",
            content=content,
            metadata={
                "title": page["properties"]["title"]["title"][0]["text"]["content"],
                "url": page["url"],
                "author": page["created_by"]["id"],
                "timestamp": page["created_time"]
            }
        )


def ingest_slack():
    slack = WebClient(token=os.getenv("SLACK_BOT_TOKEN"))

    channels = slack.conversations_list()

    for channel in channels["channels"]:
        messages = slack.conversations_history(
            channel=channel["id"]
        )

        for msg in messages["messages"]:
            if msg.get("text"):
                ingest_document(
                    source="slack",
                    content=msg["text"],
                    metadata={
                        "author": msg.get("user", "unknown"),
                        "timestamp": msg["ts"],
                        "channel": channel["name"],
                        "thread_id": msg.get("thread_ts", None)
                    }
                )

def run_startup_ingestion():
    print("Starting ingestion...")
    ingest_confluence()
    ingest_notion()
    ingest_slack()
    print("Ingestion complete")


if __name__ == "__main__":
    run_startup_ingestion()
