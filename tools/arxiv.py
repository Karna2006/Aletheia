"""
<<<<<<< HEAD
tools/arxiv.py
Integration with arXiv API (XML parsing).
"""
import httpx
import asyncio
import xml.etree.ElementTree as ET
from typing import List, Dict, Any

async def fetch_arxiv(query: str, max_results: int) -> List[Dict[str, Any]]:
    """Fetch recent papers from arXiv filtering by our internal standards."""
    url = "http://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
=======
arXiv Tool for Academic Research.

This module performs searches against the arXiv export API using an async HTTP client.
It parses the returned XML to extract paper metadata such as title, summary (abstract),
and publication date (used for year).
"""

import httpx
import xml.etree.ElementTree as ET
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

async def search_arxiv(query: str, max_results: int = 10, min_year: int = 2020) -> list[dict]:
    """
    Search arXiv via the Export API.
    
    Args:
        query: Search term.
        max_results: Max results to return.
        min_year: Minimum publication year filter.
        
    Returns:
        List of dictionaries with paper metadata.
    """
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "max_results": max_results,
        "sortBy": "submittedDate"
>>>>>>> 0fb448ea (Research Agent)
    }

    async with httpx.AsyncClient() as client:
        try:
<<<<<<< HEAD
            response = await client.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            root = ET.fromstring(response.content)
            
            results = []
            for entry in root.findall('atom:entry', ns):
                title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
                summary = entry.find('atom:summary', ns).text.strip().replace('\n', ' ')
                published = entry.find('atom:published', ns).text
                year = int(published[:4]) if published else 0
                paper_id = entry.find('atom:id', ns).text
                
                results.append({
                    "title": title,
                    "abstract": summary,
                    "doi": "", # arXiv ids serve reasonably well if needed, but no explicit doi usually returned
                    "year": year,
                    "citations": 0, # arXiv API doesn't provide citations natively
                    "url": paper_id,
                    "source": "arXiv"
                })
            return results
        except Exception as e:
            print(f"arXiv Error: {e}")
=======
            response = await client.get(url, params=params, timeout=15.0)
            response.raise_for_status()
            
            root = ET.fromstring(response.text)
            
            # arXiv namespace
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            
            papers = []
            for entry in root.findall("atom:entry", ns):
                published_el = entry.find("atom:published", ns)
                year = None
                if published_el is not None and published_el.text:
                    try:
                        # e.g., 2023-01-20T12:00:00Z
                        pub_date = datetime.strptime(published_el.text[:10], "%Y-%m-%d")
                        year = pub_date.year
                    except ValueError:
                        pass
                
                if year and min_year and year < min_year:
                    continue
                
                title_el = entry.find("atom:title", ns)
                title = title_el.text.strip().replace("\n", " ") if title_el is not None else None
                
                summary_el = entry.find("atom:summary", ns)
                abstract = summary_el.text.strip().replace("\n", " ") if summary_el is not None else None
                
                id_el = entry.find("atom:id", ns)
                paper_url = id_el.text.strip() if id_el is not None else None
                paper_id = paper_url.split("/")[-1] if paper_url else None
                
                papers.append({
                    "id": paper_id,
                    "title": title,
                    "abstract": abstract,
                    "year": year,
                    "citations": 0, # arXiv API doesn't provide citations directly
                    "doi": None,
                    "url": paper_url,
                    "source": "arXiv"
                })
                
            return papers

        except Exception as e:
            logger.error(f"Error querying arXiv: {e}")
>>>>>>> 0fb448ea (Research Agent)
            return []
