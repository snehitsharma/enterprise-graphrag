import json
from clients import groq_client
from db import neo4j_driver

EXTRACTION_PROMPT = """You are a knowledge graph extractor.
Extract entities and relationships from the following text.
 
Return JSON only:
{{
    "entities": [
        {{"id": "unique_id", "name": "entity name", "type": "Person|Topic|Policy|Project|Process|Team"}}
    ],
    "relationships": [
        {{"source": "entity_id", "target": "entity_id", "type": "RELATES_TO|OWNED_BY|REFERENCED_IN|PART_OF|MENTIONS"}}
    ]
}}
 
Text: {content}"""


def extract_and_store_graph(content: str, metadata:dict, chunk_id:str):

    response = groq_client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[
            {
                "role": "user",
                "content": EXTRACTION_PROMPT.format(content=content)
            }
        ],
        response_format={"type": "json_object"}
    )

    extracted = json.loads(response.choices[0].message.content)
    entities = extracted.get("entities",[])
    relationships = extracted.get("relationships", [])

    with neo4j_driver.session() as session:
 
        # upsert chunk node
        session.run("""
            MERGE (c:Chunk {id: $chunk_id})
            SET c.source = $source
        """,
            chunk_id=chunk_id,
            source=metadata.get("source", "")
        )
 
        # upsert entities + link to this chunk
        for entity in entities:
            session.run("""
                MERGE (e:Entity {name: $name})
                SET e.type   = $type,
                    e.source = $source,
                    e.title  = $title,
                    e.url    = $url
                WITH e
                MATCH (c:Chunk {id: $chunk_id})
                MERGE (e)-[:FOUND_IN]->(c)
            """,
                name=entity["name"],
                type=entity["type"],
                source=metadata.get("source", ""),
                title=metadata.get("title", ""),
                url=metadata.get("url", ""),
                chunk_id=chunk_id
            )
 
        # edges between entities
        for rel in relationships:
            source_entity = next((e for e in entities if e["id"] == rel["source"]), None)
            target_entity = next((e for e in entities if e["id"] == rel["target"]), None)
 
            if not source_entity or not target_entity:
                continue
 
            session.run(f"""
                MATCH (a:Entity {{name: $source_name}})
                MATCH (b:Entity {{name: $target_name}})
                MERGE (a)-[:{rel['type']}]->(b)
            """,
                source_name=source_entity["name"],
                target_name=target_entity["name"]
            )
 
    print(f"Graph updated — {len(entities)} entities, {len(relationships)} relationships for chunk {chunk_id}")


    def query_graph(query_entities: list[str]) -> list[dict]:
        results = []
    
        with neo4j_driver.session() as session:
            for entity in query_entities:
                records = session.run("""
                    MATCH (e:Entity {name: $name})-[*1..2]-(related:Entity)
                    MATCH (related)-[:FOUND_IN]->(c:Chunk)
                    RETURN DISTINCT c.id AS chunk_id, c.source AS source
                """,
                    name=entity
                )
    
                for record in records:
                    results.append({
                        "chunk_id": record["chunk_id"],
                        "source":   record["source"]
                    })
    
        # deduplicate by chunk_id
        seen = set()
        deduped = []
        for r in results:
            if r["chunk_id"] not in seen:
                seen.add(r["chunk_id"])
                deduped.append(r)
    
        return deduped
 
 
# ─── Extract Query Entities ──────────────────────────────────────
def extract_query_entities(query: str) -> list[str]:
    response = groq_client.chat.completions.create(
        model="llama3-70b-8192",
        messages=[
            {
                "role": "user",
                "content": f"""Extract the key entities from this query as a JSON list.
Return JSON only: {{"entities": ["entity1", "entity2"]}}
Query: {query}"""
            }
        ],
        response_format={"type": "json_object"}
    )
 
    extracted = json.loads(response.choices[0].message.content)
    return extracted.get("entities", [])
 