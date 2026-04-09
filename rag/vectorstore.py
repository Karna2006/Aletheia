"""
<<<<<<< HEAD
rag/vectorstore.py
Wrapper to handle either ChromaDB (local mode) or direct Supabase `pgvector` access.
"""
import os
import chromadb
from chromadb.config import Settings
from db.supabase_client import save_pdf_chunks, search_pdf_chunks
from rag.embedder import embedder
from typing import List, Dict, Any, Optional

class VectorStoreManager:
    def __init__(self):
        self.env = os.getenv("ENV", "development")
        self.persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
        self._chroma_client = None

    @property
    def chroma_client(self):
        # We only init ChromaDB if not strictly in production using Supabase only
        if self._chroma_client is None and self.env != "production":
            self._chroma_client = chromadb.PersistentClient(path=self.persist_dir, settings=Settings(anonymized_telemetry=False))
        return self._chroma_client

    async def store_chunks(self, document_id: str, chunks: List[str], chunk_indices: List[int], metadatas: List[Dict[str,Any]] = None):
        """Store chunks in both Chroma (if dev) and Supabase pgvector."""
        embeddings = embedder.embed_texts(chunks)
        
        # 1. Supabase (Always stored for persistence)
        supabase_chunks = []
        for i, text in enumerate(chunks):
            supabase_chunks.append({
                "chunk_text": text,
                "chunk_index": chunk_indices[i],
                "embedding": embeddings[i],
                "metadata": metadatas[i] if metadatas else {}
            })
        await save_pdf_chunks(document_id, supabase_chunks)

        # 2. ChromaDB (Dev only)
        if self.env != "production" and self.chroma_client:
            collection = self.chroma_client.get_or_create_collection(name="pdf_chunks")
            collection.add(
                documents=chunks,
                embeddings=embeddings,
                metadatas=metadatas or [{} for _ in chunks],
                ids=[f"{document_id}_{idx}" for idx in chunk_indices]
            )

    async def query(self, document_id: Optional[str], question: str, top_k: int = 5) -> List[Dict[str,Any]]:
        """Retrieve top k relevant chunks."""
        q_emb = embedder.embed_text(question)

        if self.env == "production":
            # Direct query to Supabase using RPC
            results = await search_pdf_chunks(document_id, q_emb, top_k)
            return results
        else:
            if not self.chroma_client:
                return []
            # Dev mode query to chromaDB
            collection = self.chroma_client.get_or_create_collection(name="pdf_chunks")
            where_clause = {"document_id": document_id} if document_id else None
            res = collection.query(
                query_embeddings=[q_emb],
                n_results=top_k,
                where=where_clause
            )
            
            output = []
            if res['documents'] and res['documents'][0]:
                for i in range(len(res['documents'][0])):
                    chunk_text = res['documents'][0][i]
                    metadata = res['metadatas'][0][i] if 'metadatas' in res else {}
                    output.append({
                        "chunk_text": chunk_text,
                        "metadata": metadata
                    })
            return output

vstore = VectorStoreManager()
=======
VectorStore utilizing Supabase with pgvector.

Stores and retrieves semantically chunked paper abstracts natively in Postgres.
"""

import os
import logging
from rag.embedder import chunk_text, embed_texts, embed_text
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()
logger = logging.getLogger(__name__)

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

def _get_client() -> Client | None:
    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.error("Missing SUPABASE_URL or SUPABASE_KEY.")
        return None
    try:
        return create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {e}")
        return None

def store_papers(papers: list[dict]):
    supabase = _get_client()
    if not supabase: return
    if not papers: return

    chunks_data = []
    
    for paper in papers:
        abstract = paper.get("abstract")
        if not abstract:
            continue
            
        chunks = chunk_text(abstract)
        try:
            chunk_embeddings = embed_texts(chunks)
        except Exception as e:
            logger.error(f"Failed to embed chunks for paper {paper.get('id')}: {e}")
            continue
            
        for chunk, embedding in zip(chunks, chunk_embeddings):
            doi = paper.get("doi")
            metadata = {
                "paper_id": str(paper.get("id")),
                "title": str(paper.get("title") or "Unknown"),
                "year": int(paper.get("year")) if paper.get("year") else 0,
                "source": str(paper.get("source") or "Unknown"),
                "doi": str(doi) if doi else "None"
            }
            
            chunks_data.append({
                "paper_id": str(paper.get("id")),
                "document": chunk,
                "metadata": metadata,
                "embedding": embedding
            })

    if chunks_data:
        try:
            # Insert in chunks of 100 to avoid huge payloads
            batch_size = 100
            for i in range(0, len(chunks_data), batch_size):
                supabase.table("research_chunks").insert(chunks_data[i:i+batch_size]).execute()
        except Exception as e:
            logger.error(f"Failed to ingest batch to Supabase pgvector: {e}")

def retrieve_context(query: str, top_k: int = 5) -> list[dict]:
    supabase = _get_client()
    if not supabase: return []
    
    try:
        query_embedding = embed_text(query)
        
        # Call the Supabase RPC function for cosine similarity matching
        res = supabase.rpc(
            "match_chunks",
            {
                "query_embedding": query_embedding,
                "match_threshold": 0.3, # Adjust threshold as needed
                "match_count": top_k
            }
        ).execute()
        
        retrieved = []
        if res.data:
            for item in res.data:
                retrieved.append({
                    "document": item.get("document"),
                    "metadata": item.get("metadata", {}),
                    "distance": 1.0 - item.get("similarity", 1.0) # Convert similarity back to distance
                })
                
        return retrieved

    except Exception as e:
        logger.error(f"Failed to retrieve context from Supabase pgvector: {e}")
        return []
>>>>>>> 0fb448ea (Research Agent)
