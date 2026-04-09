"""
<<<<<<< HEAD
agents/collector_agent.py
Parallel external API fetching.
"""
import asyncio
from graph.state import AletheiaState
from tools.semantic_scholar import fetch_semantic_scholar
from tools.openalex import fetch_openalex
from tools.arxiv import fetch_arxiv

async def collect_node(state: AletheiaState) -> AletheiaState:
    """Fetch raw papers from academic sources in parallel."""
    query = state["query"]
    config = state["config"]
    min_year = config.get("min_year", 2020)
    max_results = config.get("max_results", 10)
    
    # We will gather from all to ensure thorough coverage, asking for exactly max_results each 
    # to maintain high potential pool.
    results = await asyncio.gather(
        fetch_semantic_scholar(query, max_results, min_year),
        fetch_openalex(query, max_results, min_year),
        fetch_arxiv(query, max_results),
        return_exceptions=True
    )
    
    raw_papers = []
    for res in results:
        if isinstance(res, Exception):
            print(f"Error in collection gather: {res}")
        elif isinstance(res, list):
            raw_papers.extend(res)
            
    # De-duplicate early based on title similarity or exact match
    seen_titles = set()
    deduped = []
    for p in raw_papers:
        low_t = p['title'].lower().strip()
        if low_t not in seen_titles:
            seen_titles.add(low_t)
            deduped.append(p)
            
    state["raw_papers"] = deduped
    state["normalized_papers"] = deduped
    return state

def normalize_dedupe_node(state: AletheiaState) -> AletheiaState:
    """Further normalize. (Dedupe is done above, but keeping structure)."""
    # For future expansion
    return state
=======
Collector Agent for fetching academic papers.

Queries multiple sources asynchronously (Semantic Scholar, OpenAlex, arXiv)
and collects raw paper metadata.
"""

import asyncio
import logging
from tools.semantic_scholar import search_semanticscholar
from tools.openalex import search_openalex
from tools.arxiv import search_arxiv

logger = logging.getLogger(__name__)

async def collect_papers(query: str, max_results_per_source: int = 10, min_year: int = 2020) -> list[dict]:
    """
    Collects papers from available sources in parallel using asyncio.gather.
    
    Args:
        query: The topic/question.
        max_results_per_source: How many papers to pull per API.
        min_year: Filtering criteria.
        
    Returns:
        List of all collected papers.
    """
    logger.info(f"Collecting papers for query: '{query}'")
    
    tasks = [
        search_semanticscholar(query, max_results_per_source, min_year),
        search_openalex(query, max_results_per_source, min_year),
        search_arxiv(query, max_results_per_source, min_year)
    ]
    
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    raw_papers = []
    for i, res in enumerate(results):
        if isinstance(res, Exception):
            logger.error(f"Error in task {i}: {res}")
        elif isinstance(res, list):
            raw_papers.extend(res)
            
    logger.info(f"Gathered {len(raw_papers)} raw papers total.")
    return raw_papers

def deduplicate_papers(papers: list[dict]) -> list[dict]:
    """
    Deduplicates papers based on DOI and then title.
    """
    seen_dois = set()
    seen_titles = set()
    unique_papers = []
    
    for p in papers:
        doi = p.get("doi")
        title = p.get("title")
        
        if not title:
            continue
            
        title_norm = str(title).lower().strip()
        
        if doi and str(doi).lower() in seen_dois:
            continue
            
        if title_norm in seen_titles:
            continue
            
        if doi:
            seen_dois.add(str(doi).lower())
        seen_titles.add(title_norm)
        
        unique_papers.append(p)
        
    return unique_papers
>>>>>>> 0fb448ea (Research Agent)
