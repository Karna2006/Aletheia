"""
<<<<<<< HEAD
mcp_server/server.py
FastMCP to expose Aletheia tools to Claude.
"""
import os
import asyncio
from fastmcp import FastMCP
import httpx

mcp = FastMCP("aletheia")

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

@mcp.tool()
async def search_and_analyze(query: str, max_results: int = 10) -> dict:
    """Run the full Aletheia pipeline. Returns synthesis + top papers + resources."""
    async with httpx.AsyncClient() as client:
        # Note: Since the real app needs JWT, we assume local dev bypass or pass a dummy one.
        headers = {"Authorization": "Bearer local_dev_token"}
        res = await client.post(f"{API_BASE}/research/run", json={"query": query, "max_results": max_results}, headers=headers)
        return res.json()

@mcp.tool()
async def semantic_search(question: str, top_k: int = 5) -> list:
    """Search ChromaDB for semantically relevant paper chunks from past runs."""
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{API_BASE}/search/semantic", params={"q": question, "top_k": top_k})
        return res.json().get("results", [])

@mcp.tool()
async def query_uploaded_pdf(document_id: str, question: str) -> dict:
    """Ask a question about a previously uploaded PDF."""
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": "Bearer local_dev_token"}
        res = await client.post(f"{API_BASE}/pdf/query", json={"document_id": document_id, "question": question}, headers=headers)
        return res.json()

@mcp.tool()
async def list_research_history() -> dict:
    """List past research runs with query, date, paper count, top finding."""
    async with httpx.AsyncClient() as client:
        headers = {"Authorization": "Bearer local_dev_token"}
        res = await client.get(f"{API_BASE}/history", headers=headers)
        return res.json()

if __name__ == "__main__":
    mcp.run()
=======
FastMCP Server implementation.

Exposes research tools natively as an MCP server.
"""

from fastmcp import FastMCP
from graph.research_graph import build_graph
from db.storage import get_runs, get_papers_by_run, _get_client
from rag.vectorstore import retrieve_context
import os

mcp = FastMCP("ResearchAgent")

@mcp.tool()
async def search_and_analyze(query: str, max_results_per_source: int = 10) -> dict:
    """
    Runs the full multi-agent research pipeline.
    
    Args:
        query: The topic to research.
        max_results_per_source: Number of papers to fetch per source.
    """
    graph = build_graph()
    initial_state = {
        "query": query,
        "config": {"max_results_per_source": max_results_per_source},
        "retry_count": 0
    }
    
    # LangGraph abuild provides async invocations
    final_state = await graph.ainvoke(initial_state)
    
    # Return synthesis and top papers
    return {
        "synthesis": final_state.get("synthesis", {}),
        "report": final_state.get("report", "")
    }

@mcp.tool()
async def semantic_search_papers(question: str, top_k: int = 5) -> list:
    """
    Queries Supabase pgvector for semantically relevant papers from past runs.
    """
    context = retrieve_context(question, top_k)
    return context

@mcp.tool()  
async def get_paper_details(paper_title: str) -> dict:
    """
    Returns full analysis for a specific paper from Supabase by title.
    """
    try:
        supabase = _get_client()
        if not supabase:
            return {"error": "Supabase client not configured."}
            
        res = supabase.table("papers").select("*").ilike("title", f"%{paper_title}%").limit(1).execute()
        
        if res.data and len(res.data) > 0:
            p = res.data[0]
            if p.get("extraction_json"):
                p["extracted_data"] = p.get("extraction_json")
                del p["extraction_json"]
            return p
            
        return {"error": "Paper not found."}
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
async def list_run_history() -> list:
    """
    Returns past research runs with query, date, paper count, top finding.
    """
    runs = get_runs()
    history = []
    for r in runs:
        history.append({
            "id": r.get("id"),
            "query": r.get("query"),
            "date": r.get("run_date"),
            "paper_count": r.get("paper_count"),
            "top_finding": r.get("top_finding")
        })
    return history
>>>>>>> 0fb448ea (Research Agent)
