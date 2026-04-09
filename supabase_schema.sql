-- Enable the pgvector extension to work with embedding vectors
create extension if not exists vector;

-- Table to store high-level research runs
create table runs (
  id bigint primary key generated always as identity,
  query text not null,
  run_date timestamp with time zone default timezone('utc'::text, now()) not null,
  paper_count integer default 0,
  top_finding text,
  synthesis_json jsonb
);

-- Table to store specific parsed papers for each run
create table papers (
  id bigint primary key generated always as identity,
  run_id bigint references runs(id) on delete cascade,
  title text,
  abstract text,
  doi text,
  year integer,
  citations integer,
  source text,
  url text,
  relevance_score float,
  extraction_json jsonb
);

-- Table specifically for RAG chunks leveraging pgvector
-- HuggingFace all-MiniLM-L6-v2 generates 384 dimensional vectors
create table research_chunks (
  id bigint primary key generated always as identity,
  paper_id text,
  document text,
  metadata jsonb,
  embedding vector(384)
);

-- Create a function (Remote Procedure Call) to match chunks by cosine similarity
create or rescue function match_chunks (
  query_embedding vector(384),
  match_threshold float,
  match_count int
)
returns table (
  id bigint,
  document text,
  metadata jsonb,
  similarity float
)
language sql stable
as $$
  select
    research_chunks.id,
    research_chunks.document,
    research_chunks.metadata,
    1 - (research_chunks.embedding <=> query_embedding) as similarity
  from research_chunks
  where 1 - (research_chunks.embedding <=> query_embedding) > match_threshold
  order by similarity desc
  limit match_count;
$$;
