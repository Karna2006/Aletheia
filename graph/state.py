"""
graph/state.py
TypedDict definitions for LangGraph state representation.
"""
from typing import TypedDict, List, Dict, Any, Optional

class AletheiaState(TypedDict):
    """Represents the global state for the execution of the research graph."""
    query: str
    config: Dict[str, Any]
    raw_papers: List[Dict[str, Any]]
    normalized_papers: List[Dict[str, Any]]
    analyzed_papers: List[Dict[str, Any]]
    scored_papers: List[Dict[str, Any]]
    synthesis: Dict[str, Any]
    resources: Dict[str, List[Dict[str, Any]]] # {paper_id or title: [links]}
    eval_report: Dict[str, Any]
    retry_count: int
    error: Optional[str]
    run_id: str
