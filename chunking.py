from langchain.text_splitter import RecursiveCharacterTextSplitter


from config import (
    CONFLUENCE_CHUNK_SIZE,CONFLUENCE_CHUNK_OVERLAP,
    NOTION_CHUNK_SIZE,NOTION_CHUNK_OVERLAP,
    SLACK_CHUNK_SIZE, SLACK_CHUNK_OVERLAP
)

Confluence_splitter = RecursiveCharacterTextSplitter(
    chunk_size = CONFLUENCE_CHUNK_SIZE,
    chunk_overlap = CONFLUENCE_CHUNK_OVERLAP
)

Notion_splitter = RecursiveCharacterTextSplitter(
    chunk_size = NOTION_CHUNK_SIZE,
    chunk_overlap = NOTION_CHUNK_OVERLAP
)
Slack_splitter = RecursiveCharacterTextSplitter(
    chunk_size = SLACK_CHUNK_SIZE,
    chunk_overlap = SLACK_CHUNK_OVERLAP
)


splitters = {
    "confluence": Confluence_splitter,
    "notion": Notion_splitter,
    "slack": Slack_splitter
}

def chunk(source: str, content: str)->list[str]:
        return splitters[source].split_text(content)
