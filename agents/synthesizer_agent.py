"""
<<<<<<< HEAD
agents/synthesizer_agent.py
Synthesis using context + retrieved links.
"""
import os
import json
import asyncio
from langchain_groq import ChatGroq
from graph.state import AletheiaState
from tools.ddg_search import fetch_resources_for_paper

def get_synthesizer_llm():
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.4,
        max_tokens=2000,
        model_kwargs={"response_format": {"type": "json_object"}}
    )

async def synthesize_node(state: AletheiaState) -> AletheiaState:
    scored = state.get("scored_papers", [])
    top_papers = scored[:10]  # Only top 10
    
    with open("prompts/synthesizer_system.txt", "r") as f:
        sys_prompt = f.read()
        
    prompt = "Synthesize the following top research papers based on the query: " + state["query"] + "\n\n"
    for i, p in enumerate(top_papers):
        prompt += f"Paper {i}:\nTitle: {p['title']}\nFindings: {p.get('extraction_json', {}).get('key_findings', [])}\nMethodology: {p.get('extraction_json', {}).get('methodology', '')}\n\n"
        
    llm = get_synthesizer_llm()
    try:
        res = await llm.ainvoke([("system", sys_prompt), ("human", prompt)])
        data = json.loads(res.content)
        state["synthesis"] = data
    except Exception as e:
        print(f"Error in synthesize: {e}")
        state["synthesis"] = {"error": str(e)}

    return state

async def fetch_resources_node(state: AletheiaState) -> AletheiaState:
    """Run post-synthesis. Fetch external resources for top 5 papers."""
    top_papers = state.get("scored_papers", [])[:5]
    resources_map = {}
    
    for p in top_papers:
        tags = p.get("extraction_json", {}).get("relevance_tags", [])
        links = await fetch_resources_for_paper(p["title"], tags)
        resources_map[p["title"]] = links
        
    state["resources"] = resources_map
    return state
=======
Synthesizer Agent.

Assembles an actionable review output using top scored papers
and their RAG retrieved context chunks via the Groq LLM.
"""

import json
import logging
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_community.tools.ddg_search import DuckDuckGoSearchRun

logger = logging.getLogger(__name__)

async def synthesize_results(query: str, top_papers: list[dict], rag_context: list[dict]) -> dict:
    """
    Synthesizes the final report.
    
    Args:
        query: User search query.
        top_papers: The highest scored, validated papers.
        rag_context: Chunks retrieved from local ChromaDB.
        
    Returns:
        JSON dict of synthesized data.
    """
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.2, # slightly more creative for synthesis
        model_kwargs={"response_format": {"type": "json_object"}}
    )

    try:
        with open("prompts/synthesizer_system.txt", "r", encoding="utf-8") as f:
            system_prompt = f.read()
    except Exception as e:
        logger.error(f"Failed to load synthesizer system prompt: {e}")
        system_prompt = "Return valid JSON containing synthesis."

    # Prepare Context
    context_str = f"QUERY: {query}\n\nTOP PAPERS:\n"
    for i, p in enumerate(top_papers):
        context_str += f"\n[{i+1}] {p.get('title')} ({p.get('year')})\nExtracted: {json.dumps(p.get('extracted_data', {}))}\n"

    context_str += "\n\nSEMANTIC CHUNKS (RAG):\n"
    for j, c in enumerate(rag_context):
        context_str += f"\nChunk {j+1}: {c.get('document')}\n"

    # Fetch supplemental links via DuckDuckGo
    search = DuckDuckGoSearchRun()
    external_links_context = ""
    try:
        ddg_results = search.run(f"{query} review overview")
        external_links_context = f"\n\nEXTERNAL WEB SEARCH RESULTS (Use these to cite actual hyperlinks for resources/videos):\n{ddg_results}\n"
    except Exception as e:
        logger.warning(f"DDG Search failed: {e}")

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=context_str + external_links_context)
    ]
    
    try:
        response = await llm.ainvoke(messages)
        text = response.content.strip()
        
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
            
        synthesis = json.loads(text.strip())
        return synthesis
        
    except Exception as e:
        logger.error(f"Synthesizer failed: {e}")
        return {
            "executive_summary": f"Failed to generate synthesis: {e}",
            "research_gaps": [],
            "future_directions": [],
            "consensus_findings": [],
            "conflicting_findings": [],
            "top_papers": []
        }
>>>>>>> 0fb448ea (Research Agent)
