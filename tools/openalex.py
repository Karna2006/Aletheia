"""
<<<<<<< HEAD
tools/openalex.py
Integration with OpenAlex API with inverted index abstract reconstruction.
"""
import httpx
import asyncio
from typing import List, Dict, Any

def reconstruct_abstract(inverted_index: Dict[str, List[int]]) -> str:
    """Reconstruct abstract string from inverted index."""
    if not inverted_index:
        return ""
    words = []
    for word, positions in inverted_index.items():
        for pos in positions:
            words.append((pos, word))
    words.sort(key=lambda x: x[0])
    return " ".join([w[1] for w in words])

async def fetch_openalex(query: str, per_page: int, min_year: int) -> List[Dict[str, Any]]:
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": per_page,
        "filter": f"publication_year:{min_year}-",
        "select": "title,abstract_inverted_index,publication_year,cited_by_count,doi,id"
=======
OpenAlex Tool for Academic Research.

This module performs async searches via the OpenAlex API.
It rebuilds textual abstracts from OpenAlex's abstract_inverted_index.
"""

import httpx
import logging

logger = logging.getLogger(__name__)

def reconstruct_abstract(inverted_index: dict) -> str | None:
    """
    Reconstructs an abstract text from an inverted index.
    The inverted index is a dictionary where keys are words and values are lists of positions.
    """
    if not inverted_index:
        return None
    
    # Create a list big enough for all positions
    word_positions = []
    for word, positions in inverted_index.items():
        for pos in positions:
            word_positions.append((pos, word))
    
    word_positions.sort(key=lambda x: x[0])
    return " ".join([word for _, word in word_positions])

async def search_openalex(query: str, max_results: int = 10, min_year: int = 2020) -> list[dict]:
    """
    Search OpenAlex works for papers matching the given query.

    Args:
        query: Search term.
        max_results: Limit of results.
        min_year: Minimum publication year.

    Returns:
        List of dictionaries with paper metadata.
    """
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per-page": max_results,
        "filter": f"publication_year:{min_year}-" if min_year else "",
        "select": "id,title,abstract_inverted_index,publication_year,cited_by_count,doi,primary_location"
>>>>>>> 0fb448ea (Research Agent)
    }

    async with httpx.AsyncClient() as client:
        try:
<<<<<<< HEAD
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            
            results = []
            for item in data.get("results", []):
                title = item.get("title")
                if not title:
                    continue
                
                abstract = reconstruct_abstract(item.get("abstract_inverted_index") or {})
                url_str = item.get("doi") or item.get("id", "")
                
                results.append({
                    "title": title,
                    "abstract": abstract,
                    "doi": item.get("doi", "").replace("https://doi.org/", ""),
                    "year": item.get("publication_year", 0),
                    "citations": item.get("cited_by_count", 0),
                    "url": url_str,
                    "source": "OpenAlex"
                })
            return results
        except Exception as e:
            print(f"OpenAlex Error: {e}")
=======
            response = await client.get(url, params=params, timeout=15.0)
            response.raise_for_status()
            data = response.json()
            
            papers = []
            for item in data.get("results", []):
                abstract = reconstruct_abstract(item.get("abstract_inverted_index"))
                
                # Fetch URL
                primary_loc = item.get("primary_location") or {}
                landing_page_url = primary_loc.get("landing_page_url")

                papers.append({
                    "id": item.get("id"),
                    "title": item.get("title"),
                    "abstract": abstract,
                    "year": item.get("publication_year"),
                    "citations": item.get("cited_by_count") or 0,
                    "doi": item.get("doi"),
                    "url": landing_page_url,
                    "source": "OpenAlex"
                })
            
            return papers

        except Exception as e:
            logger.error(f"Error querying OpenAlex: {e}")
>>>>>>> 0fb448ea (Research Agent)
            return []
