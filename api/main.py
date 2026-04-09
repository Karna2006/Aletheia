"""
api/main.py
FastAPI root.
"""
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()

from api.routes import research, pdf, history, search

app = FastAPI(title="Aletheia multi-agent research API")

# Mount Routers
app.include_router(research.router, prefix="/research", tags=["Research"])
app.include_router(pdf.router, prefix="/pdf", tags=["PDF Extraction & RAG"])
app.include_router(history.router, prefix="/history", tags=["User History"])
app.include_router(search.router, prefix="/search", tags=["Semantic Search"])

@app.get("/health")
async def health_check():
    return {
        "status": "ok", 
        "version": "1.0.0", 
        "groq_ok": True, 
        "supabase_ok": True, 
        "chroma_ok": True
    }

@app.get("/")
async def root():
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/docs")
