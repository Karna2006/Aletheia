"""
Storage capabilities utilizing Supabase for remote PostgreSQL persistence.

Maintains execution runs and paper records.
"""

import os
import json
from datetime import datetime
import logging
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()
logger = logging.getLogger(__name__)

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

def _get_client() -> Client | None:
    if not SUPABASE_URL or not SUPABASE_KEY:
        logger.error("Missing SUPABASE_URL or SUPABASE_KEY. Cannot connect to database.")
        return None
    try:
        return create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {e}")
        return None

def init_db():
    """No-op for Supabase. Migrations should be handled via the SQL dashboard."""
    pass

def save_run(query: str, paper_count: int, top_finding: str, synthesis: dict, papers: list[dict]) -> int:
    supabase = _get_client()
    if not supabase: return -1
    
    try:
        # Insert run
        run_data = {
            "query": query,
            "run_date": datetime.now().isoformat(),
            "paper_count": paper_count,
            "top_finding": top_finding,
            "synthesis_json": synthesis
        }
        res = supabase.table("runs").insert(run_data).execute()
        if not res.data:
            return -1
            
        run_id = res.data[0]["id"]
        
        # Insert papers
        papers_data = []
        for paper in papers:
            papers_data.append({
                "run_id": run_id,
                "title": paper.get("title"),
                "abstract": paper.get("abstract"),
                "doi": paper.get("doi"),
                "year": paper.get("year"),
                "citations": paper.get("citations"),
                "source": paper.get("source"),
                "url": paper.get("url"),
                "relevance_score": paper.get("score"),
                "extraction_json": paper.get("extracted_data", {})
            })
            
        if papers_data:
            supabase.table("papers").insert(papers_data).execute()
            
        return run_id
    except Exception as e:
        logger.error(f"Failed to save run to Supabase: {e}")
        return -1

def get_runs() -> list[dict]:
    supabase = _get_client()
    if not supabase: return []
    try:
        res = supabase.table("runs").select("*").order("id", desc=True).execute()
        return res.data
    except Exception as e:
        logger.error(f"Failed to fetch runs from Supabase: {e}")
        return []

def get_papers_by_run(run_id: int) -> list[dict]:
    supabase = _get_client()
    if not supabase: return []
    try:
        res = supabase.table("papers").select("*").eq("run_id", run_id).execute()
        
        papers = []
        for p in res.data:
            # Reconstruct the expected format
            p["extracted_data"] = p.get("extraction_json", {})
            papers.append(p)
            
        return papers
    except Exception as e:
        logger.error(f"Failed to fetch papers for run {run_id}: {e}")
        return []
