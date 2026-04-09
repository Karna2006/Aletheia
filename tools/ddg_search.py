"""
tools/ddg_search.py
Resource finder using DuckDuckGo to match topics to Youtube/Medium etc.
"""
import asyncio
from typing import List, Dict, Any

try:
    from langchain_community.tools import DuckDuckGoSearchRun
except ImportError as exc:
    DuckDuckGoSearchRun = None
    DDG_IMPORT_ERROR = exc
else:
    DDG_IMPORT_ERROR = None

def classify_url(url: str) -> str:
    """Classify the type of resource based on URL."""
    url_lower = url.lower()
    if 'youtube.com' in url_lower or 'youtu.be' in url_lower:
        return 'video'
    elif 'arxiv.org' in url_lower or '.pdf' in url_lower:
        return 'paper'
    return 'article'

async def fetch_resources_for_paper(paper_title: str, tags: List[str]) -> List[Dict[str, Any]]:
    """Search for external media and linked articles using DDG."""
    if DuckDuckGoSearchRun is None:
        print(
            "Optional DuckDuckGo search is unavailable because ddgs could not be imported. "
            "The core app will still run without this feature."
        )
        return []

    try:
        search = DuckDuckGoSearchRun()
    except Exception as exc:
        print(
            "Optional DuckDuckGo search is unavailable because DuckDuckGoSearchRun could not be initialized:",
            exc,
        )
        return []

    tags_str = ' '.join(tags[:2]) if tags else ""
    queries = [
        f"{paper_title} explained youtube",
        f"{tags_str} tutorial medium OR towardsdatascience",
        f"{paper_title} site:arxiv.org"
    ]
    
    results = []
    urls_seen = set()
    
    # DDG Search tool relies on sync. Wrap in to_thread.
    for query in queries:
        try:
            # DuckDuckGo occasionally rate limits
            res_string = await asyncio.to_thread(search.run, query)
            # DDG tool returns a string typically formatted with snippets: "[snippet] url..."
            # In a real rigorous environment you should extract cleanly via regex or ddg_search api
            # Simplistic extraction: Just storing the raw result chunk or parsing links.
            # We will generate a mock-list parsing from text for now:
            parts = res_string.split("]")
            for p in parts:
                if "http" in p:
                    url_start = p.find("http")
                    # simple extraction: till next whitespace or end
                    url_str = p[url_start:].split()[0].strip()
                    
                    if url_str not in urls_seen:
                        urls_seen.add(url_str)
                        results.append({
                            "title": f"Resource regarding {tags_str if tags else paper_title[:10]}",
                            "url": url_str,
                            "type": classify_url(url_str),
                            "source": "DuckDuckGo"
                        })
        except Exception as e:
            print(f"DDG Search error on {query}: {e}")
            
    return results[:5] # top 5 aggregated
