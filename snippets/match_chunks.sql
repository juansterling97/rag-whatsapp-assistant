-- pgvector similarity search for RAG retrieval (Supabase / PostgreSQL).
-- Reference schema with placeholder names. Requires the `vector` extension.

create extension if not exists vector;

create table if not exists doc_chunks (
    id          bigint generated always as identity primary key,
    content     text,
    metadata    jsonb,
    embedding   vector(512)   -- matches the embedding model dimension
);

-- Approximate nearest-neighbour index for fast search at scale.
create index if not exists doc_chunks_embedding_idx
    on doc_chunks using ivfflat (embedding vector_cosine_ops)
    with (lists = 100);

-- Returns the top `match_count` chunks most similar to the query embedding,
-- optionally filtered by a metadata JSON match.
create or replace function match_doc_chunks(
    query_embedding vector(512),
    match_count     int default 5,
    filter          jsonb default '{}'
)
returns table (
    id          bigint,
    content     text,
    metadata    jsonb,
    similarity  float
)
language sql stable
as $$
    select
        dc.id,
        dc.content,
        dc.metadata,
        1 - (dc.embedding <=> query_embedding) as similarity
    from doc_chunks dc
    where dc.metadata @> filter
    order by dc.embedding <=> query_embedding
    limit match_count;
$$;
