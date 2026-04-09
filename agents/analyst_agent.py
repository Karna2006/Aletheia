"""
<<<<<<< HEAD
agents/analyst_agent.py
LLM Analyst to extract structured information using Groq.
"""
import os
import json
import asyncio
from langchain_groq import ChatGroq
from graph.state import AletheiaState

def get_analyst_llm():
    return ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.2,
        max_tokens=1500,
        model_kwargs={"response_format": {"type": "json_object"}}
    )

async def analyze_node(state: AletheiaState) -> AletheiaState:
    """Batch analyze papers using Groq."""
    papers = state["normalized_papers"]
    if not papers:
        state["analyzed_papers"] = []
        return state

    with open("prompts/analyst_system.txt", "r") as f:
        system_prompt = f.read()

    llm = get_analyst_llm()
    analyzed_papers = []
    
    # Process in batches of 5
    batch_size = 5
    for i in range(0, len(papers), batch_size):
        batch = papers[i:i+batch_size]
        batch_prompt = "Process this batch of papers:\n"
        for idx, p in enumerate(batch):
            global_idx = i + idx
            batch_prompt += f"Paper {global_idx}:\nTitle: {p['title']}\nAbstract: {p['abstract'][:2000]}\n\n"
            
        try:
            # We enforce json via model_kwargs but also need a wrapper object pattern
            res = await llm.ainvoke([("system", system_prompt), ("human", batch_prompt + " Ensure you output a valid JSON object wrapping an array: {\"results\": [...]}")])
            data = json.loads(res.content)
            
            # Accomodate either raw array or wrapped
            results_array = data.get("results", data) if isinstance(data, dict) else data
            
            if isinstance(results_array, list):
                for extracted in results_array:
                    idx = extracted.get("paper_index")
                    if idx is not None and 0 <= idx < len(papers):
                        combined = papers[idx].copy()
                        combined["extraction_json"] = extracted
                        analyzed_papers.append(combined)
        except Exception as e:
            print(f"Extraction error in batch {i}: {e}")
            # Mark failed ones with empty extractions to maintain length 
            for j in range(len(batch)):
                combined = batch[j].copy()
                combined["extraction_json"] = {"error": str(e)}
                analyzed_papers.append(combined)

    state["analyzed_papers"] = analyzed_papers
    return state
=======
Analyst Agent.

Calls Groq LLM to extract structured elements from academic abstracts.
"""

import os
import json
import asyncio
import logging
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

async def analyze_papers(papers: list[dict]) -> list[dict]:
    """
    Extracts structured data from papers using Groq LLM in batches.
    
    Args:
        papers: List of paper dicts.
        
    Returns:
        List of paper dicts with 'extracted_data' attached.
    """
    if not papers:
        return []
    
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0,
        model_kwargs={"response_format": {"type": "json_object"}}
    )

    try:
        with open("prompts/analyst_system.txt", "r", encoding="utf-8") as f:
            system_prompt = f.read()
    except Exception as e:
        logger.error(f"Failed to load analyst system prompt: {e}")
        system_prompt = "Return valid JSON extraction."

    async def _analyze_single(paper):
        # Check if already processed (for retries)
        if paper.get("extracted_data") and getattr(paper, "extraction_valid", False):
            return paper

        content = f"Title: {paper.get('title')}\nAbstract: {paper.get('abstract')}"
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
            
            extracted_data = json.loads(text.strip())
            paper["extracted_data"] = extracted_data
            
        except Exception as e:
            logger.error(f"Error extracting paper {paper.get('id')}: {e}")
            paper["extracted_data"] = {
                "research_question": None,
                "methodology": None,
                "key_findings": [],
                "limitations": [],
                "relevance_tags": [],
                "notes": f"Extraction failed: {e}"
            }
        return paper

    # Process in batches of 5
    batch_size = 5
    analyzed_papers = []
    
    for i in range(0, len(papers), batch_size):
        batch = papers[i : i + batch_size]
        tasks = [_analyze_single(p) for p in batch]
        results = await asyncio.gather(*tasks)
        analyzed_papers.extend(results)
        
    return analyzed_papers
>>>>>>> 0fb448ea (Research Agent)
