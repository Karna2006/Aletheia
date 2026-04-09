"""
<<<<<<< HEAD
tools/semantic_scholar.py
Integration with Semantic Scholar API.
"""
import httpx
import asyncio
from typing import List, Dict, Any

async def fetch_semantic_scholar(query: str, limit: int, min_year: int) -> List[Dict[str, Any]]:
    """
    Search Semantic Scholar API and normalize results.
=======
Semantic Scholar Tool for Academic Research.

This module provides async functions to perform searches against the Semantic Scholar API.
It retrieves paper metadata, including title, abstract, year, citations, and DOI.
Includes logic for handling rate limits (HTTP 429) via exponential backoff.
"""

import httpx
import asyncio
import logging

logger = logging.getLogger(__name__)

async def search_semanticscholar(query: str, max_results: int = 10, min_year: int = 2020) -> list[dict]:
    """
    Search Semantic Scholar for papers matching the given query.

    Args:
        query: The search string.
        max_results: Max number of returned papers.
        min_year: Minimum publication year threshold (used as filter if possible, otherwise ignored here).

    Returns:
        List of dictionaries containing paper metadata.
>>>>>>> 0fb448ea (Research Agent)
    """
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
<<<<<<< HEAD
        "limit": limit,
        "fields": "title,abstract,year,citationCount,externalIds,url"
    }

    async with httpx.AsyncClient() as client:
        for attempt in range(3):
            try:
                response = await client.get(url, params=params, timeout=10.0)
                if response.status_code == 429:
                    await asyncio.sleep(2 ** attempt)
                    continue
                response.raise_for_status()
                data = response.json()
                
                results = []
                for item in data.get("data", []):
                    if not item.get("title") or item.get("year", 0) < min_year:
                        continue
                    
                    doi = item.get("externalIds", {}).get("DOI", "")
                    
                    results.append({
                        "title": item.get("title"),
                        "abstract": item.get("abstract", "") or "",
                        "doi": doi,
                        "year": item.get("year", 0),
                        "citations": item.get("citationCount", 0),
                        "url": item.get("url", ""),
                        "source": "SemanticScholar"
                    })
                return results
            except Exception as e:
                print(f"Semantic Scholar Error (attempt {attempt+1}): {e}")
                await asyncio.sleep(1)
        
        return []
=======
        "limit": max_results,
        "fields": "title,abstract,year,citationCount,externalIds,url"
    }

    retries = 3
    base_delay = 1.0

    async with httpx.AsyncClient() as client:
        for attempt in range(retries):
            try:
                response = await client.get(url, params=params, timeout=15.0)
                
                if response.status_code == 429:
                    logger.warning(f"Semantic Scholar rate limited (429). Attempt {attempt + 1}/{retries}.")
                    await asyncio.sleep(base_delay * (2 ** attempt))
                    continue

                response.raise_for_status()
                data = response.json()
                
                papers = []
                for item in data.get("data", []):
                    # Filter by minimum year if provided
                    year = item.get("year")
                    if year and min_year and year < min_year:
                        continue

                    # Extract doi safely
                    external_ids = item.get("externalIds") or {}
                    doi = external_ids.get("DOI")

                    papers.append({
                        "id": item.get("paperId"),
                        "title": item.get("title"),
                        "abstract": item.get("abstract"),
                        "year": year,
                        "citations": item.get("citationCount") or 0,
                        "doi": doi,
                        "url": item.get("url"),
                        "source": "Semantic Scholar"
                    })
                return papers

            except Exception as e:
                logger.error(f"Error querying Semantic Scholar: {e}")
                if attempt == retries - 1:
                    return []
                await asyncio.sleep(base_delay * (2 ** attempt))

    return []
>>>>>>> 0fb448ea (Research Agent)
