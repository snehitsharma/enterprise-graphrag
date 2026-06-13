import os
import json
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from clients import genai
from neo4j import GraphDatabase

from config import (
    EMBEDDING_MODEL,
    VECTOR_DIM,
    QDRANT_URL,
    QDRANT_API_KEY,
    REDIS_URL,
    SESSION_TTL,
    COLLECTIONS,
    GEMINI_API_KEY,
    NEO4J_URL, 
    NEO4J_USER, 
    NEO4J_PASSWORD
)




def embed(text:str) ->list[float]:
    result = genai.embed.content(
        model = EMBEDDING_MODEL,
        content= text,
        task_type="retrieval_query"
    )
    return result["embedding"]


qdrant = QdrantClient(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY
)

try:
    neo4j_driver = GraphDatabase.driver(NEO4J_URL, auth=(NEO4J_USER, NEO4J_PASSWORD))
    print("Neo4j connected")
except Exception as e:
    print(f"Neo4j connection failed: {e}")
    neo4j_driver = None

def init_qdrant():

    existing = [c.name for c in qdrant.get_collections().collections]

    for name in COLLECTIONS:
        if name not in existing:
            qdrant.create_collection(
                collection_name= name,
                vector_config = VectorParams(
                    size = VECTOR_DIM,
                    distance = Distance.COSINE
                )
            )
            print("Created_Collections: {name}")

        else:
            print("Collections already exists: {name}")



if __name__ == "__main__":
    init_qdrant()