"""
api/routes/research.py
Triggers LangGraph.
"""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from api.auth import verify_jwt
from graph.research_graph import graph_app
from db.supabase_client import create_run, save_paper, update_run_synthesis, get_run
import json

router = APIRouter()

class ResearchRequest(BaseModel):
    query: str
    min_year: int = 2020
    max_results: int = 10
    relevance_threshold: int = 12

@router.post("/run")
async def run_research(req: ResearchRequest, user_id: str = Depends(verify_jwt)):
    run_id = await create_run(user_id, req.query, req.dict())
    
    initial_state = {
        "query": req.query,
        "config": req.dict(),
        "retry_count": 0,
        "run_id": run_id,
        "raw_papers": [],
        "normalized_papers": [],
        "analyzed_papers": [],
        "scored_papers": [],
        "synthesis": {},
        "resources": {},
        "eval_report": {},
        "error": None
    }
    
    try:
        # Graph execution (using synchronous api for async runner equivalent)
        # LangGraph invoke currently supports async via ainvoke
        final_state = await graph_app.ainvoke(initial_state)
        
        scored = final_state.get("scored_papers", [])
        synthesis = final_state.get("synthesis", {})
        resources = final_state.get("resources", {})
        
        # Save papers
        for p in scored:
            res_links = resources.get(p["title"], [])
            await save_paper(run_id, p, {"links": res_links})
            
        top_finding = ""
        if isinstance(synthesis, dict) and "executive_summary" in synthesis:
            top_finding = synthesis["executive_summary"][:100] + "..."
            
        await update_run_synthesis(run_id, synthesis, len(scored), top_finding)
        
        return {
            "run_id": run_id,
            "synthesis": synthesis,
            "scored_papers": scored,
            "resources": resources,
            "eval_report": final_state.get("eval_report", {})
        }
        
    except Exception as e:
        print(f"Error during graph execution: {e}")
        return {"error": str(e), "run_id": run_id}

@router.get("/run/{run_id}")
async def fetch_run(run_id: str, user_id: str = Depends(verify_jwt)):
    data = await get_run(run_id)
    return data
