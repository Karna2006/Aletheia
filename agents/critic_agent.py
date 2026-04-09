"""
<<<<<<< HEAD
agents/critic_agent.py
Evaluate research quality and filter.
"""
from graph.state import AletheiaState
from datetime import datetime

def critic_node(state: AletheiaState) -> AletheiaState:
    analyzed = state["analyzed_papers"]
    config = state["config"]
    keywords = state["query"].lower().split()
    threshold = config.get("relevance_threshold", 12)
    current_year = datetime.now().year
    
    scored = []
    valid_count = 0
    
    for p in analyzed:
        title = p["title"].lower()
        abstract = p["abstract"].lower()
        year = p["year"]
        citations = p["citations"]
        
        # Scoring Formula
        t_score = min(sum(3 for kw in keywords if kw in title), 12)
        a_score = min(sum(1 for kw in keywords if kw in abstract), 6)
        c_score = min(citations / 10, 5)
        if year >= current_year - 2:
            r_score = 3
        elif year >= current_year - 5:
            r_score = 1
        else:
            r_score = 0
            
        total = t_score + a_score + c_score + r_score
        
        extraction = p.get("extraction_json", {})
        
        # Checking schema
        req_keys = ["research_question", "methodology", "key_findings", "limitations"]
        is_valid = all(k in extraction for k in req_keys) and isinstance(extraction.get("key_findings"), list) and len(extraction.get("key_findings", [])) > 0
        
        if is_valid:
            valid_count += 1
            
        p["relevance_score"] = total
        p["eval_valid"] = is_valid
        
        if total >= threshold:
            scored.append(p)
            
    # Sort highest score first
    scored.sort(key=lambda x: x["relevance_score"], reverse=True)
    
    total_papers = max(len(analyzed), 1)
    state["eval_report"] = {
        "schema_ok_pct": (valid_count / total_papers) * 100,
        "kept_papers": len(scored)
    }
    
    state["scored_papers"] = scored
    return state

def should_retry(state: AletheiaState) -> str:
    """Conditional Edge logic."""
    if state["eval_report"]["schema_ok_pct"] < 85 and state["retry_count"] < 2:
        state["retry_count"] += 1
        return "re-analyze"
    return "synthesize"
=======
Critic Agent.

Scores papers based on keyword relevance and quality metrics.
Invokes an LLM to evaluate the validity of Analyst extractions.
"""

import json
import logging
from typing import Tuple
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

def _compute_heuristic_score(paper: dict, query: str) -> float:
    """
    Computes a numeric score based on keywords, citations, and recency.
    """
    score = 0.0
    
    # 1. Relevance: naive keyword overlap in title and abstract
    query_terms = set(word.lower() for word in query.split() if len(word) > 3)
    title = str(paper.get("title", "")).lower()
    abstract = str(paper.get("abstract", "")).lower()
    
    for term in query_terms:
        if term in title:
            score += 3.0
        if term in abstract:
            score += 1.0
            
    # 2. Quality: citations
    citations = paper.get("citations") or 0
    if citations > 100:
        score += 5.0
    elif citations > 20:
        score += 3.0
    elif citations > 5:
        score += 1.0
        
    # 3. Recency
    year = paper.get("year")
    if year:
        # Assuming current year is 2026 roughly or higher
        # The prompt requested min_year=2020 by default.
        if year >= 2025:
            score += 4.0
        elif year >= 2023:
            score += 2.0
            
    return score

async def critique_papers(papers: list[dict], query: str, threshold: float = 12.0) -> Tuple[list[dict], bool]:
    """
    Evaluates paper extractions and calculates scores.
    
    Args:
        papers: List of paper dicts.
        query: User search query for scoring.
        threshold: The threshold to flag low quality papers.
        
    Returns:
        (scored_papers, all_valid)
    """
    if not papers:
        return [], True

    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        model_kwargs={"response_format": {"type": "json_object"}}
    )

    try:
        with open("prompts/critic_system.txt", "r", encoding="utf-8") as f:
            system_prompt = f.read()
    except Exception as e:
        logger.error(f"Failed to load critic system prompt: {e}")
        system_prompt = "Return JSON."

    # First, calculate heuristic scores
    for p in papers:
        p["score"] = _compute_heuristic_score(p, query)
        p["low_quality"] = (p["score"] < threshold)
        
    # Now build the payload for LLM validation
    # We will send batched lists to avoid tokens limit.
    # We will send 10 papers per batch.
    
    batch_size = 10
    all_valid = True
    
    for i in range(0, len(papers), batch_size):
        batch = papers[i:i+batch_size]
        
        payload_items = []
        for j, p in enumerate(batch):
            payload_items.append({
                "paper_id": i + j, # Global tracking index
                "title": p.get("title"),
                "extracted_data": p.get("extracted_data")
            })

        content = json.dumps(payload_items, indent=2)
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=content)
        ]
        
        try:
            response = await llm.ainvoke(messages)
            text = response.content.strip()
            
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
                
            eval_data = json.loads(text.strip())
            evaluations = eval_data.get("evaluations", [])
            
            for ev in evaluations:
                pid = ev.get("paper_id")
                valid = ev.get("extraction_valid", False)
                if pid is not None and 0 <= pid < len(papers):
                    papers[pid]["extraction_valid"] = valid
                    if not valid:
                        all_valid = False
                        
        except Exception as e:
            logger.error(f"Critic LLM evaluation failed: {e}")
            # Automatically assume valid if LLM fails, to break infinite loops
            for p in batch:
                p["extraction_valid"] = p.get("extraction_valid", True)
                
    return papers, all_valid
>>>>>>> 0fb448ea (Research Agent)
