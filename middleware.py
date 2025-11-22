from fastapi import Header, HTTPException, Depends
from functools import wraps
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()
INTERNAL_KEY = os.getenv("INTERNAL_API_KEY", "default-secret-key")


def verify_api_key(x_internal_api_key: str = Header(None)):
    """Verify the API key from header"""
    if x_internal_api_key != INTERNAL_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return True


def require_auth(func):
    """Authentication middleware decorator"""
    @wraps(func)
    async def wrapper(body: dict, authorized: bool = Depends(verify_api_key)):
        return await func(body)
    return wrapper
