from dotenv import load_dotenv
import os

load_dotenv()

#llm

LLM_Model ="llama-3.3-70b-versatile"          # Groq model
LLM_TEMPERATURE = 0.1                           # low temp for factual RAG answers
MAX_TOKENS = 1024          


# ─── Embedding ───────────────────────────────────────────────────
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")  # Gemini
VECTOR_DIM = 768                                # Gemini text-embedding-004 output dim

# ─── Qdrant ──────────────────────────────────────────────────────
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTIONS = ["confluence", "notion", "slack", "cache"]





# ─── Chunking ────────────────────────────────────────────────────
#confluence
CONFLUENCE_CHUNK_SIZE = 1024                             # tokens per chunk
CONFLUENCE_CHUNK_OVERLAP = 100                              # overlap between chunks to preserve context

NOTION_CHUNK_SIZE = 512
NOTION_CHUNK_OVERLAP = 50

SLACK_CHUNK_SIZE = 256
SLACK_CHUNK_OVERLAP = 20


# ─── Retrieval ───────────────────────────────────────────────────
TOP_K = 10                                      # how many chunks to retrieve before reranking
TOP_N = 3                                       # how many chunks to keep after reranking
HYBRID_ALPHA = 0.7                              # 0 = pure sparse, 1 = pure dense, 0.7 = dense heavy

# ─── Context Window ──────────────────────────────────────────────
MAX_CONTEXT_TOKENS = 4096                       # max tokens passed to LLM as context

# ─── Retry ───────────────────────────────────────────────────────
MAX_RETRIES = 3                                 # max retry attempts before giving up

# ─── API Keys ────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ___ Neo4j ────────────────────────────────────────────────────
NEO4J_URL      = os.getenv("NEO4J_URL", "bolt://localhost:7687")
NEO4J_USER     = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")