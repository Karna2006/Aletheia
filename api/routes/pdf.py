"""
api/routes/pdf.py
Handles PDF upload and RAG Q&A.
"""
from fastapi import APIRouter, Depends, UploadFile, File, Form
from pydantic import BaseModel
from api.auth import verify_jwt
from rag.pdf_pipeline import process_pdf
from rag.vectorstore import vstore
from langchain_groq import ChatGroq
import os

router = APIRouter()

class PDFQueryRequest(BaseModel):
    document_id: str
    question: str
    top_k: int = 5

@router.post("/upload")
async def upload_document(file: UploadFile = File(...), user_id: str = Depends(verify_jwt)):
    contents = await file.read()
    doc_id = await process_pdf(user_id, file.filename, contents)
    return {"document_id": doc_id, "filename": file.filename, "status": "processing"}

@router.post("/query")
async def query_document(req: PDFQueryRequest, user_id: str = Depends(verify_jwt)):
    chunks = await vstore.query(req.document_id, req.question, req.top_k)
    
    if not chunks:
        return {"answer": "No relevant context found.", "sources": []}
        
    context = "\n\n".join([c["chunk_text"] for c in chunks])
    prompt = f"Answer the following question based ONLY on the provided context.\n\nContext:\n{context}\n\nQuestion:\n{req.question}"
    
    llm = ChatGroq(
        api_key=os.getenv("GROQ_API_KEY"),
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0.1
    )
    
    res = await llm.ainvoke([("system", "You are a precise document analysis assistant."), ("human", prompt)])
    
    sources = []
    for c in chunks:
        sources.append({
            "chunk_text": c["chunk_text"][:100] + "...",
            "page": c.get("metadata", {}).get("page", 0),
            "confidence": 0.9 # pseudo val
        })
        
    return {"answer": res.content, "sources": sources, "model_used": os.getenv("GROQ_MODEL")}
