"""
api/auth.py
JWT Middleware checks.
"""
import os
from fastapi import Header, HTTPException, Depends
from db.supabase_client import get_supabase_client

async def verify_jwt(authorization: str = Header(None)) -> str:
    """Verify JWT against Supabase and return User ID."""
    # Since we are creating a portfolio piece and want seamless frontend, we will mock auth if running locally or not set up
    # In production with Streamlit+Supabase, Streamlit handles Auth and passes JWT
    if not authorization:
        # Provide a fallback user id for local testing without UI login
        if os.getenv("ENV") != "production":
            return "00000000-0000-0000-0000-000000000000"
        raise HTTPException(status_code=401, detail="Authorization header missing")
        
    token = authorization.replace("Bearer ", "")
    client = get_supabase_client()
    try:
        # Supabase Python client currently doesn't natively expose a synchronous `verify_jwt` easily
        # The typical way is using auth.get_user(token)
        res = client.auth.get_user(token)
        if res.user:
            return res.user.id
        raise Exception("Invalid token")
    except Exception as e:
        if os.getenv("ENV") != "production":
            return "00000000-0000-0000-0000-000000000000"
        raise HTTPException(status_code=401, detail=f"Invalid credentials: {e}")
