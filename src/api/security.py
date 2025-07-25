# api/security.py

from fastapi import Header, HTTPException, status
import config

async def verify_api_key(x_api_key: str = Header(...)):
    """یک وابستگی (Dependency) برای بررسی امنیتی API Key."""
    if x_api_key != config.INTERNAL_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )