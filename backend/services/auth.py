"""
Shared authentication dependency for BizPilot AI.

WHY THIS FILE EXISTS:
─────────────────────
Every protected endpoint needs to know WHICH business the request belongs to.
We NEVER trust a `business_id` sent in the request body — that would let any
logged-in user pretend to be another business (a critical security hole).

Instead, the frontend sends the Supabase JWT in the `Authorization` header.
This dependency:
  1. Reads the JWT from the header
  2. Asks Supabase "who is this user?"
  3. Looks up that user's `business_id` in the `users` table
  4. Returns the verified `business_id`

This is the ONLY correct way to identify a tenant in a multi-tenant app.
"""

from typing import Optional, cast
from fastapi import Header, HTTPException, status
from services.supabase import get_client


async def get_business_id(authorization: Optional[str] = Header(default=None)) -> str:
    """
    FastAPI dependency that extracts and verifies business_id from a JWT.

    Usage in a router:
        @router.get("/stats")
        async def get_stats(business_id: str = Depends(get_business_id)):
            ...

    Parameters:
        authorization: automatically injected from the `Authorization` header.
                       Expected format: "Bearer <supabase_jwt>"

    Returns:
        The verified business_id (uuid string) for the authenticated user.

    Raises:
        HTTPException 401 — if the header is missing, token is invalid,
        or the user has no business_id in the database.
    """
    # ── 1. Validate header format ──────────────────────────────────────
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is missing.",
        )

    # Strip the "Bearer " prefix → we just want the raw JWT token
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token format. Expected 'Bearer <token>'.",
        )

    # ── 2. Ask Supabase to verify the token and identify the user ──────
    # get_client() with no args returns the service-role client (bypasses RLS).
    # We use it ONLY to call auth.get_user() — we are NOT reading business data
    # with it. The business_id lookup below is a simple join table read.
    client = get_client()

    try:
        user_response = client.auth.get_user(token)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token verification failed: {str(exc)}",
        )

    # Supabase returns the user object inside `.user`
    if not user_response or not user_response.user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    user_id = user_response.user.id

    # ── 3. Look up this user's business_id ─────────────────────────────
    try:
        row = (
            client.table("users")
            .select("business_id")
            .eq("id", user_id)
            .single()
            .execute()
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not resolve business for user: {str(exc)}",
        )

    data: dict = cast(dict, row.data) if row.data else {}
    if not data or not data.get("business_id"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not linked to any business. Registration may be incomplete.",
        )

    # ── 4. Return the verified business_id ─────────────────────────────
    return str(data["business_id"])