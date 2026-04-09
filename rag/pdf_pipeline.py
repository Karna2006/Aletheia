"""
rag/pdf_pipeline.py
PyMuPDF logic to parse, chunk, embed, and push to Storage + Vector DB.
"""
import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rag.vectorstore import vstore
from db.supabase_client import upload_pdf, create_pdf_document, update_pdf_status
import os
import asyncio
from typing import Tuple

async def process_pdf(user_id: str, filename: str, file_bytes: bytes) -> str:
    """End-to-end PDF processing pipeline."""
    # 1. Upload raw PDF to Supabase Storage
    storage_path = await upload_pdf(user_id, filename, file_bytes)
    
    # 2. Create DB tracker
    doc_id = await create_pdf_document(user_id, filename, storage_path)
    
    # Run heavy processing in thread
    loop = asyncio.get_event_loop()
    try:
        await loop.run_in_executor(None, _extract_and_chunk, file_bytes, doc_id)
        await update_pdf_status(doc_id, "ready")
    except Exception as e:
        print(f"Error processing PDF {doc_id}: {e}")
        await update_pdf_status(doc_id, "failed")
        
    return doc_id

def _extract_and_chunk(file_bytes: bytes, doc_id: str):
    """Synchronous CPU bound extraction task."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    all_text_with_metadata = []
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        all_text_with_metadata.append({"text": text, "page": page_num + 1})
        
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=int(os.getenv("PDF_CHUNK_SIZE", 500)),
        chunk_overlap=int(os.getenv("PDF_CHUNK_OVERLAP", 50))
    )
    
    final_chunks = []
    final_indices = []
    final_metadata = []
    global_idx = 0
    
    for page_data in all_text_with_metadata:
        chunks = splitter.split_text(page_data["text"])
        for c in chunks:
            if not c.strip(): continue
            final_chunks.append(c)
            final_indices.append(global_idx)
            final_metadata.append({"page": page_data["page"], "document_id": doc_id})
            global_idx += 1
            
    # Push to vector store
    asyncio.run(vstore.store_chunks(doc_id, final_chunks, final_indices, final_metadata))
