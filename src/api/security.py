# src/api/security.py
from fastapi import Header, HTTPException, status
import src.config

async def verify_api_key(x_api_key: str = Header(...)):
    """
    A dependency to verify the API Key in requests.
    """
    if x_api_key != src.config.INTERNAL_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )