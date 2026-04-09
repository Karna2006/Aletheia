"""
db/supabase_client.py
Handles all interactions with Supabase, including runs, papers, PDF upload, and pgvector.
"""
import os
from supabase import create_client, Client
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

def get_supabase_client() -> Client:
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_ANON_KEY")
    if not url or not key:
        raise ValueError("Missing Supabase credentials in environment variables.")
    return create_client(url, key)

async def create_run(user_id: str, query: str, config: Dict[str, Any]) -> str:
    client = get_supabase_client()
    try:
        res = client.table("runs").insert({"user_id": user_id, "query": query}).execute()
        if res.data:
            return res.data[0]["id"]
        raise Exception("No data returned on run creation")
    except Exception as e:
        print(f"Error creating run: {e}")
        return ""

async def save_paper(run_id: str, paper_dict: Dict[str, Any], resources: Dict[str, Any] = None) -> str:
    client = get_supabase_client()
    try:
        data = {
            "run_id": run_id,
            "title": paper_dict.get("title"),
            "abstract": paper_dict.get("abstract"),
            "doi": paper_dict.get("doi"),
            "year": paper_dict.get("year"),
            "citations": paper_dict.get("citations"),
            "source": paper_dict.get("source"),
            "url": paper_dict.get("url"),
            "relevance_score": paper_dict.get("relevance_score"),
            "extraction_json": paper_dict.get("extraction_json", {}),
            "resources_json": resources or {}
        }
        res = client.table("papers").insert(data).execute()
        if res.data:
            return res.data[0]["id"]
        return ""
    except Exception as e:
        print(f"Error saving paper: {e}")
        return ""

async def update_run_synthesis(run_id: str, synthesis: Dict[str, Any], paper_count: int, top_finding: str):
    client = get_supabase_client()
    try:
        client.table("runs").update({
            "synthesis_json": synthesis,
            "paper_count": paper_count,
            "top_finding": top_finding
        }).eq("id", run_id).execute()
    except Exception as e:
        print(f"Error updating run synthesis: {e}")

async def get_run(run_id: str) -> Dict[str, Any]:
    client = get_supabase_client()
    try:
        res = client.table("runs").select("*").eq("id", run_id).execute()
        return res.data[0] if res.data else {}
    except Exception as e:
        print(f"Error fetching run {run_id}: {e}")
        return {}

async def get_user_history(user_id: str) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    try:
        res = client.table("runs").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return res.data
    except Exception as e:
        print(f"Error fetching user history for {user_id}: {e}")
        return []

async def upload_pdf(user_id: str, filename: str, file_bytes: bytes) -> str:
    client = get_supabase_client()
    try:
        storage_path = f"{user_id}/{filename}"
        bucket_name = "research-pdfs"
        client.storage.from_(bucket_name).upload(storage_path, file_bytes, {"upsert": "true"})
        return storage_path
    except Exception as e:
        print(f"Error uploading PDF: {e}")
        # Note: If bucket doesn't exist, it might fail. Ensure 'research-pdfs' is created.
        raise

async def create_pdf_document(user_id: str, filename: str, storage_path: str) -> str:
    client = get_supabase_client()
    try:
        res = client.table("pdf_documents").insert({
            "user_id": user_id,
            "filename": filename,
            "storage_path": storage_path,
            "status": "processing"
        }).execute()
        if res.data:
            return res.data[0]["id"]
        return ""
    except Exception as e:
        print(f"Error creating PDF document: {e}")
        raise

async def save_pdf_chunks(doc_id: str, chunks: List[Dict[str, Any]]):
    client = get_supabase_client()
    try:
        for chunk in chunks:
            chunk["document_id"] = doc_id
        # chunk structure: {chunk_text, chunk_index, embedding (list[float]), metadata}
        # In supabase-py, inserts accept dicts.
        client.table("pdf_chunks").insert(chunks).execute()
    except Exception as e:
        print(f"Error saving PDF chunks: {e}")

async def search_pdf_chunks(doc_id: Optional[str], query_embedding: List[float], top_k: int) -> List[Dict[str, Any]]:
    # Supabase RPC wrapper for pgvector
    client = get_supabase_client()
    try:
        params = {"query_embedding": query_embedding, "match_threshold": 0.0, "match_count": top_k}
        if doc_id:
            params["filter_doc_id"] = doc_id 
        # Note: requires custom RPC in Supabase if match_documents is used. 
        # For simple query via client without RPC, fallback method or define the RPC.
        # Assuming an RPC named `match_pdf_chunks` has been setup. If not, raw SQL isn't directly exposed nicely.
        # Let's write the expected RPC call 'match_pdf_chunks' that takes query_embedding, match_count.
        res = client.rpc("match_pdf_chunks", params).execute()
        return res.data if res.data else []
    except Exception as e:
        print(f"Error searching chunks: {e}")
        return []

async def update_pdf_status(doc_id: str, status: str):
    client = get_supabase_client()
    try:
        client.table("pdf_documents").update({"status": status}).eq("id", doc_id).execute()
    except Exception as e:
        print(f"Error updating pdf status: {e}")
