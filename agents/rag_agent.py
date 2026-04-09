"""
<<<<<<< HEAD
agents/rag_agent.py
Two modes: STORE mode for incoming papers, RETRIEVE mode for synthesized contexts.
"""
import asyncio
from graph.state import AletheiaState
from rag.vectorstore import vstore

async def rag_store_node(state: AletheiaState) -> AletheiaState:
    """STORE mode: chunk incoming abstracts and load them to the DBs."""
    papers = state["normalized_papers"]
    chunks = []
    indices = []
    metadata = []
    
    # Simple chunking for abstracts: split by sentence or approximate length
    # Given they are abstracts, they might be 150-300 words. Treating as 1 chunk each mostly.
    for i, paper in enumerate(papers):
        abstract = paper.get("abstract", "")
        if len(abstract) > 50:
            chunks.append(abstract)
            indices.append(i)
            # Use pseudo run_id as document id
            metadata.append({
                "title": paper["title"],
                "year": paper["year"],
                "source": paper["source"]
            })
            
    if chunks:
        # Since this is run context, we use the graph run_id
        await vstore.store_chunks(state["run_id"], chunks, indices, metadata)
        
    return state
=======
RAG Agent.

Wraps vectorstore functionalities for LangGraph orchestration.
Responsible for storing and retrieving context from ChromaDB.
"""

from rag.vectorstore import store_papers, retrieve_context
import logging

logger = logging.getLogger(__name__)

def evaluate_and_store(papers: list[dict]):
    """
    Invokes the embedding and storing of deduplicated papers.
    
    Args:
        papers: the list of normalized papers.
    """
    logger.info(f"Storing {len(papers)} papers in VectorStore...")
    store_papers(papers)

def retrieve_paper_context(query: str, top_k: int = 5) -> list[dict]:
    """
    Retrieves semantic chunks relevant to the given query.
    
    Args:
        query: The natural language search query.
        top_k: Number of most similar chunks to get back.
        
    Returns:
        List of chunks with associated paper metadata.
    """
    logger.info(f"Retrieving context for query: '{query}'")
    return retrieve_context(query, top_k)
>>>>>>> 0fb448ea (Research Agent)
