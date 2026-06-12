# RAG WhatsApp Assistant

A reference architecture for an AI assistant that answers questions from a
private knowledge base (PDFs, spreadsheets, notes, databases) and replies over
WhatsApp. Built with an **LLM + Retrieval-Augmented Generation (RAG)** pipeline
so answers are grounded in your own documents instead of hallucinated.

This repository documents the architecture and the key building blocks. The code
samples are sanitized reference implementations using placeholder values — not a
client's production system.

## Architecture

![Architecture](docs/architecture.png)

```
User (WhatsApp)
   -> WhatsApp Cloud API (webhook)
      -> Orchestration layer (n8n)
         -> Embed the question  (Voyage embeddings)
         -> Vector search       (Supabase / pgvector)
         -> Build grounded prompt with retrieved chunks
         -> LLM answer           (Claude)
      -> Reply back to the user
```

Three design pillars:

1. **Knowledge** — documents are chunked, embedded and stored in a vector
   database so the assistant can retrieve the most relevant passages per query.
2. **Live data** — beyond static docs, the assistant can call tools to read
   fresh data (spreadsheets, databases) when a question needs current values.
3. **Safety** — strict grounding rules: if retrieval returns nothing relevant,
   the assistant says so instead of inventing an answer.

## Stack

- **LLM:** Claude (Anthropic API)
- **Embeddings:** Voyage AI
- **Vector store:** Supabase (PostgreSQL + pgvector)
- **Orchestration:** n8n
- **Channel:** WhatsApp Cloud API

## Repository contents

| File | What it shows |
|------|---------------|
| `snippets/embed_and_search.py` | Embedding a query and running a vector similarity search |
| `snippets/grounded_prompt.py`  | Building a grounded prompt + anti-hallucination system rules |
| `snippets/match_chunks.sql`    | The pgvector similarity-search function |
| `docs/architecture.png`        | The architecture diagram above |

## Notes

- All identifiers, keys, table names and data in this repo are placeholders.
- Designed to be cost-efficient at scale (batched classification, small
  embedding model, cached lookups).
- This pattern has been used in production to turn multi-minute manual document
  lookups into instant, grounded answers over chat.

---

Built by [@juansterling97](https://github.com/juansterling97) ·
AI Automation Engineer (RAG chatbots, AI agents, n8n workflows).
