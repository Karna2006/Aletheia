"""
api/routes/history.py
Fetch user runs.
"""
from fastapi import APIRouter, Depends
from api.auth import verify_jwt
from db.supabase_client import get_user_history

router = APIRouter()

@router.get("/")
async def list_history(user_id: str = Depends(verify_jwt)):
    data = await get_user_history(user_id)
    return {"history": data}
