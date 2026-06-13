# Enterprise GraphRAG

A production-grade GraphRAG system for enterprise knowledge bases. Connects Confluence, Notion, and Slack into a unified knowledge graph — enabling retrieval that understands relationships across sources, not just semantic similarity.

## How It Works

**Ingest time:**
Documents are chunked, embedded, and stored in Qdrant. An LLM extracts entities and relationships from each chunk and builds a knowledge graph in Neo4j. Entities are linked to their source chunks — so the graph knows where every piece of knowledge lives.

**Query time:**
The query is checked against a semantic cache first. If no cache hit, entities are extracted from the query and used to traverse the knowledge graph (2 hops). The connected chunks are retrieved from Qdrant via hybrid search, reranked by a cross-encoder, and passed to the LLM for generation.

## Architecture

```
Query
  └── Cache Check (Qdrant semantic cache + query rewriting)
        └── Input Guardrails
              └── GraphRAG (Neo4j traversal → chunk IDs)
                    └── Retrieval (Qdrant hybrid search)
                          └── Reranker (cross-encoder)
                                └── Context Window (token management)
                                      └── Generation (Groq Llama 3.3 70B)
                                            └── Output Guardrails
                                                  └── Cache Write
```

## Stack

| Component | Technology |
|-----------|------------|
| LLM | Groq — Llama 3.3 70B |
| Embeddings | Gemini text-embedding-004 (768-dim) |
| Vector DB | Qdrant |
| Graph DB | Neo4j |
| Entity Extraction | Groq — Llama 3.1 8B |
| Reranker | cross-encoder/ms-marco-MiniLM-L-6-v2 (local) |
| Framework | LangGraph |
| API | FastAPI |

## Project Structure

```
├── main.py                  # FastAPI entry point
├── graph.py                 # LangGraph pipeline
├── graphrag.py              # GraphRAG logic (ingest + query)
├── ingestion.py             # Document ingestion + source connectors
├── chunking.py              # Chunking logic per source
├── conversation_memory.py   # Query rewriting for ambiguous queries
├── state.py                 # LangGraph state definition
├── config.py                # All configuration constants
├── db.py                    # Qdrant + Neo4j clients + embed()
├── clients.py               # Groq client
├── Dockerfile
├── docker-compose.yml
└── nodes/
    ├── cache.py             # Semantic cache check + write
    ├── guardrails.py        # Input + output safety
    ├── graphrag.py          # GraphRAG node
    ├── retrieval.py         # Hybrid search
    ├── reranker.py          # Cross-encoder reranking
    ├── context_window.py    # Token budget management
    └── generation.py        # LLM generation + citations
```

## Quickstart

**1. Clone the repo**
```bash
git clone https://github.com/yourusername/enterprise-graphrag
cd enterprise-graphrag
```

**2. Set up environment variables**
```bash
cp .env.example .env
# open .env and fill in your API keys
```

**3. Start everything**
```bash
docker-compose up
```

That's it. Qdrant, Neo4j, and the API all start together.

First run will download the reranker model (~80MB) and cache it. Subsequent runs use the cache — no re-download.

**4. Run ingestion**
```bash
docker-compose exec api python ingestion.py
```

**5. Query the API**
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "what is the leave policy?"}'
```

## API

### Query
```bash
POST /query
{
    "query": "what is the leave policy?"
}
```

```json
{
    "answer": "The leave policy states...",
    "citations": ["confluence: HR Handbook", "notion: Q3 Planning"],
    "cache_hit": false,
    "response_cached": true
}
```

### Health
```bash
GET /health
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Groq API key |
| `GEMINI_API_KEY` | Gemini API key for embeddings |
| `QDRANT_URL` | Qdrant URL (auto-set in Docker) |
| `QDRANT_API_KEY` | Qdrant API key (not needed for local) |
| `NEO4J_URL` | Neo4j URL (auto-set in Docker) |
| `NEO4J_USER` | Neo4j username |
| `NEO4J_PASSWORD` | Neo4j password |
| `CONFLUENCE_URL` | Your Confluence instance URL |
| `CONFLUENCE_USER` | Confluence username/email |
| `CONFLUENCE_API_KEY` | Confluence API key |
| `CONFLUENCE_SPACE` | Confluence space key to ingest |
| `NOTION_API_KEY` | Notion integration token |
| `SLACK_BOT_TOKEN` | Slack bot token |

## Why GraphRAG?

Plain RAG finds chunks that are **semantically similar** to your query. GraphRAG finds chunks that are **connected** to your query through relationships.

If the leave policy lives in Confluence, was discussed in a Slack thread, and a decision was logged in Notion — plain RAG might find one of those. GraphRAG finds all three because the knowledge graph encoded those relationships at ingest time.

This matters most in enterprise environments where knowledge is distributed across multiple sources and the connections between pieces of information are as important as the information itself.

## Roadmap

- [ ] Document deletion with graph cleanup
- [ ] Conversation graph memory (v2 session memory using GraphRAG)
- [ ] Google Drive connector
- [ ] Evaluation suite (RAGAS)
- [ ] Streaming responses