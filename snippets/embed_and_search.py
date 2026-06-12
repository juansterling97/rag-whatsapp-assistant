"""
Embed a user query and run a vector similarity search over a knowledge base.

Reference implementation. All values are placeholders — set real ones via
environment variables, never hardcode keys.
"""

import os
import requests

VOYAGE_API_KEY = os.environ["VOYAGE_API_KEY"]
SUPABASE_URL = os.environ["SUPABASE_URL"]          # https://YOUR-PROJECT.supabase.co
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_KEY"]

EMBED_MODEL = "voyage-3-lite"   # small, cheap, 512 dims
MATCH_COUNT = 5                 # top-k chunks to retrieve


def embed_query(text: str) -> list[float]:
    """Return the embedding vector for a query string."""
    resp = requests.post(
        "https://api.voyageai.com/v1/embeddings",
        headers={"Authorization": f"Bearer {VOYAGE_API_KEY}"},
        json={"input": [text], "model": EMBED_MODEL, "input_type": "query"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.data[0]["embedding"] if hasattr(resp, "data") else resp.json()["data"][0]["embedding"]


def search_chunks(query: str, doc_filter: dict | None = None) -> list[dict]:
    """Embed the query and call the pgvector match function via Supabase RPC."""
    embedding = embed_query(query)
    resp = requests.post(
        f"{SUPABASE_URL}/rest/v1/rpc/match_doc_chunks",
        headers={
            "apikey": SUPABASE_KEY,
            "Authorization": f"Bearer {SUPABASE_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "query_embedding": embedding,
            "match_count": MATCH_COUNT,
            "filter": doc_filter or {},
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    results = search_chunks("What is the warranty policy for returns?")
    for r in results:
        print(f"[{r.get('similarity'):.3f}] {r.get('content')[:120]}...")
