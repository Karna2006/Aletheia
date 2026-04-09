import uvicorn
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
import tempfile
from pypdf import PdfReader

# Imports for existing tools
from graph.research_graph import build_graph
from rag.embedder import chunk_text, embed_texts
from rag.vectorstore import _get_client
from db.storage import get_runs

app = FastAPI(title="AI Research API", version="2.0")

# Allow CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ResearchRequest(BaseModel):
    query: str
    min_year: int = 2020
    max_results_per_source: int = 5
    relevance_threshold: float = 10.0

@app.post("/research")
async def run_research(req: ResearchRequest):
    graph = build_graph()
    initial_state = {
        "query": req.query,
        "config": {
            "max_results_per_source": req.max_results_per_source,
            "min_year": req.min_year,
            "relevance_threshold": req.relevance_threshold
        },
        "retry_count": 0
    }
    
    # Run graph fully asynchronously
    final_state = await graph.ainvoke(initial_state)
    return {
        "synthesis": final_state.get("synthesis", {}),
        "report": final_state.get("report", ""),
        "scored_papers": [p for p in final_state.get("scored_papers", []) if p.get("extraction_valid")]
    }

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """Uploads a PDF, chunks it, and saves to vector db"""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
        
    try:
        # Save temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
            
        # Extract text via pypdf
        reader = PdfReader(tmp_path)
        full_text = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                full_text += text
                
        os.remove(tmp_path)
        
        if not full_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from PDF.")
            
        # Chunk text
        chunks = chunk_text(full_text)
        embeddings = embed_texts(chunks)
        
        # Store to Supabase
        supabase = _get_client()
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection failed.")
            
        chunks_data = []
        for chunk, embedding in zip(chunks, embeddings):
            chunks_data.append({
                "paper_id": f"UPLOAD_{file.filename}",
                "document": chunk,
                "metadata": {"source": "user_uploaded", "title": file.filename},
                "embedding": embedding
            })
            
        if chunks_data:
            batch_size = 100
            for i in range(0, len(chunks_data), batch_size):
                supabase.table("research_chunks").insert(chunks_data[i:i+batch_size]).execute()
                
        return {"status": "success", "chunks_stored": len(chunks_data), "filename": file.filename}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class ChatRequest(BaseModel):
    question: str
    filename: str

@app.post("/chat_doc")
async def chat_with_doc(req: ChatRequest):
    """Answers a question using only chunks from the specified uploaded document."""
    from rag.embedder import embed_text
    from langchain_groq import ChatGroq
    from langchain_core.messages import SystemMessage, HumanMessage
    
    supabase = _get_client()
    if not supabase:
        raise HTTPException(500, "DB Error")
    
    q_emb = embed_text(req.question)
    
    # Retrieve exactly from this document
    res = supabase.rpc(
        "match_chunks",
        {
            "query_embedding": q_emb,
            "match_threshold": 0.2,
            "match_count": 5
        }
    ).execute()
    
    # Filter strictly to the requested document (RPC doesn't take metadata filters easily in basic setup)
    relevant_chunks = [ch["document"] for ch in res.data if ch.get("metadata", {}).get("title") == req.filename]
    
    if not relevant_chunks:
        return {"answer": "I couldn't find relevant information in the uploaded document."}
        
    context_str = "\n".join(relevant_chunks)
    
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    messages = [
        SystemMessage(content="You are an expert assistant. Answer the user's question using ONLY the provided text chunks. Provide markdown links if referencing external URLs."),
        HumanMessage(content=f"Context:\n{context_str}\n\nQuestion: {req.question}")
    ]
    
    response = await llm.ainvoke(messages)
    return {"answer": response.content}

@app.get("/history")
async def retrieve_history():
    runs = get_runs()
    return runs

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
