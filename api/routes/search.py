"""
api/routes/search.py
Semantic search across vector chunks.
"""
from fastapi import APIRouter
from rag.vectorstore import vstore

router = APIRouter()

@router.get("/semantic")
async def semantic_search(q: str, top_k: int = 5):
    chunks = await vstore.query(None, q, top_k)
    return {"results": chunks}
