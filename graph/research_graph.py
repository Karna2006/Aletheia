"""
<<<<<<< HEAD
graph/research_graph.py
LangGraph bindings.
"""
from langgraph.graph import StateGraph, END
from graph.state import AletheiaState
from agents.collector_agent import collect_node, normalize_dedupe_node
from agents.rag_agent import rag_store_node
from agents.analyst_agent import analyze_node
from agents.critic_agent import critic_node, should_retry
from agents.synthesizer_agent import synthesize_node, fetch_resources_node

def build_research_graph():
    builder = StateGraph(AletheiaState)
    
    # Add nodes
    builder.add_node("collect", collect_node)
    builder.add_node("normalize_dedupe", normalize_dedupe_node)
    builder.add_node("rag_store", rag_store_node)
    builder.add_node("analyze", analyze_node)
    builder.add_node("critique", critic_node)
    builder.add_node("synthesize", synthesize_node)
    builder.add_node("fetch_resources", fetch_resources_node)

    # Edge logic
    builder.set_entry_point("collect")
    builder.add_edge("collect", "normalize_dedupe")
    builder.add_edge("normalize_dedupe", "rag_store")
    builder.add_edge("rag_store", "analyze")
    builder.add_edge("analyze", "critique")
    
    # Conditional logic
    builder.add_conditional_edges("critique", should_retry, {
        "re-analyze": "analyze",
        "synthesize": "synthesize"
    })
    
    builder.add_edge("synthesize", "fetch_resources")
    builder.add_edge("fetch_resources", END)
    
    return builder.compile()

graph_app = build_research_graph()
=======
LangGraph Orchestration.

Defines the stateful graph that coordinates collecting,
embedding, analyzing, critiquing, and synthesizing papers.
"""

import logging
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END

from agents.collector_agent import collect_papers, deduplicate_papers
from agents.rag_agent import evaluate_and_store, retrieve_paper_context
from agents.analyst_agent import analyze_papers
from agents.critic_agent import critique_papers
from agents.synthesizer_agent import synthesize_results
from db.storage import save_run

logger = logging.getLogger(__name__)

class ResearchState(TypedDict):
    query: str
    config: dict
    raw_papers: list[dict]
    normalized_papers: list[dict]
    analyzed_papers: list[dict]
    scored_papers: list[dict]
    synthesis: dict
    report: str
    eval_report: str
    retry_count: int

async def collect_node(state: ResearchState) -> dict:
    query = state["query"]
    cfg = state.get("config", {})
    max_res = cfg.get("max_results_per_source", 10)
    min_year = cfg.get("min_year", 2020)
    
    raw = await collect_papers(query, max_res, min_year)
    return {"raw_papers": raw, "retry_count": 0}

async def normalize_dedupe_node(state: ResearchState) -> dict:
    raw = state.get("raw_papers", [])
    unique = deduplicate_papers(raw)
    return {"normalized_papers": unique, "analyzed_papers": unique}

async def rag_store_node(state: ResearchState) -> dict:
    papers = state.get("normalized_papers", [])
    evaluate_and_store(papers)
    # Return nothing to update, state stays the same
    return {}

async def analyze_node(state: ResearchState) -> dict:
    # If we are retrying, we might have scored_papers containing validation flags.
    # Otherwise, we use analyzed_papers (which is initially normalized_papers).
    papers_to_analyze = state.get("scored_papers") if state.get("scored_papers") else state.get("analyzed_papers", [])
    
    analyzed = await analyze_papers(papers_to_analyze)
    return {"analyzed_papers": analyzed}

async def critique_node(state: ResearchState) -> dict:
    papers = state.get("analyzed_papers", [])
    query = state["query"]
    cfg = state.get("config", {})
    threshold = cfg.get("relevance_threshold", 12.0)
    
    scored, all_valid = await critique_papers(papers, query, threshold)
    return {"scored_papers": scored, "eval_report": "Valid" if all_valid else "Invalid"}

def conditional_route(state: ResearchState) -> str:
    all_valid = (state.get("eval_report") == "Valid")
    retries = state.get("retry_count", 0)
    
    if not all_valid and retries < 2:
        logger.info(f"Retrying analysis... (Retry count: {retries + 1})")
        return "analyze"
    return "synthesize"

# A small state update node that increments retry inside the edge logic or before?
# Let's increment retry before we route back if needed, or right here.
# Actually LangGraph conditional edges don't update state.
# We can add an increment node or just do it in analyze. Let's do it in a proxy node.
# Better: increment in critique_node.

# Wait, modifying critique node to increment retry count:
async def real_critique_node(state: ResearchState) -> dict:
    papers = state.get("analyzed_papers", [])
    query = state["query"]
    cfg = state.get("config", {})
    threshold = cfg.get("relevance_threshold", 12.0)
    retries = state.get("retry_count", 0)
    
    scored, all_valid = await critique_papers(papers, query, threshold)
    return {
        "scored_papers": scored, 
        "eval_report": "Valid" if all_valid else "Invalid",
        # We increment retry_count so the next run knows we tried.
        "retry_count": retries + 1 if not all_valid else retries
    }

async def synthesize_node(state: ResearchState) -> dict:
    query = state["query"]
    papers = state.get("scored_papers", [])
    
    # Filter only valid, high-score papers for synthesis. Top N (e.g. 10).
    valid_papers = [p for p in papers if p.get("extraction_valid") and not p.get("low_quality")]
    valid_papers.sort(key=lambda x: x.get("score", 0), reverse=True)
    top_papers = valid_papers[:10]
    
    rag_context = retrieve_paper_context(query, top_k=5)
    
    synthesis = await synthesize_results(query, top_papers, rag_context)
    return {"synthesis": synthesis}

async def deliver_node(state: ResearchState) -> dict:
    """Final node to save to database."""
    query = state["query"]
    papers = state.get("scored_papers", [])
    synthesis = state.get("synthesis", {})
    
    # Get top finding safely
    top_finding = "No findings available."
    if synthesis and "consensus_findings" in synthesis:
        findings = synthesis["consensus_findings"]
        if findings and len(findings) > 0:
            top_finding = findings[0]

    valid_papers_count = len([p for p in papers if p.get("extraction_valid") and not p.get("low_quality")])
            
    # Save everything to db
    save_run(query, valid_papers_count, top_finding, synthesis, papers)
    
    report = f"Delivery complete. {valid_papers_count} valid high-quality papers synthesized."
    return {"report": report}


def build_graph() -> StateGraph:
    workflow = StateGraph(ResearchState)
    
    workflow.add_node("collect", collect_node)
    workflow.add_node("normalize_dedupe", normalize_dedupe_node)
    workflow.add_node("rag_store", rag_store_node)
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("critique", real_critique_node)
    workflow.add_node("synthesize", synthesize_node)
    workflow.add_node("deliver", deliver_node)
    
    workflow.set_entry_point("collect")
    workflow.add_edge("collect", "normalize_dedupe")
    workflow.add_edge("normalize_dedupe", "rag_store")
    workflow.add_edge("rag_store", "analyze")
    workflow.add_edge("analyze", "critique")
    
    workflow.add_conditional_edges(
        "critique",
        conditional_route,
        {
            "analyze": "analyze",
            "synthesize": "synthesize"
        }
    )
    
    workflow.add_edge("synthesize", "deliver")
    workflow.add_edge("deliver", END)
    
    return workflow.compile()
>>>>>>> 0fb448ea (Research Agent)
