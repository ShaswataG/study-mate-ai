from fastapi import Header, HTTPException, Request, status
from starlette.status import HTTP_401_UNAUTHORIZED
from app.config import settings
import httpx
import os

SERVICE_TOKEN = os.getenv("SERVICE_TOKEN")

def verify_service_token(x_service_auth: str = Header(..., alias="X-Service-Auth")):
    if not SERVICE_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Service token not configured"
        )
    if x_service_auth != SERVICE_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid service authentication token"
        )
    return True

async def verify_clerk_token(token: str | None) -> dict | None:
    """
    Replace this stub with actual Clerk verification.
    Options:
      - Use Clerk server SDK (recommended).
      - Or fetch JWKS and verify JWT locally.
    For now this function calls Clerk's JWKS / introspection endpoint (if provided),
    or returns a dummy user for dev.
    """ 
    if not token:
        return None

    # TODO: Replace with real verification. Example uses httpx to call remote verify endpoint.
    # If you have Clerk's webhook/SDK, use that instead.
    if settings.CLERK_JWKS_URL:
        # Example placeholder
        async with httpx.AsyncClient() as client:
            # perform verification call if you have such endpoint
            # The actual API and payload depends on Clerk configuration.
            return {"sub": "mock-user-id"}  # placeholder
    # fallback: dev mode stub
    return {"sub": "dev-user-id"}
