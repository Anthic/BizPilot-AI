"""
Agents router for BizPilot AI.

This router exposes the AI chat endpoint. The frontend sends a user message,
the CEO Agent (LangGraph orchestrator) routes it to the right sub-agent,
and the response is returned.

SECURITY: business_id is NOT read from the request body. It is extracted from
the Supabase JWT via the get_business_id dependency. This ensures a user can
only ever query their own business's data — they cannot ask the agent about
another business by sending a fake business_id.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from fastapi import APIRouter, Depends
from schemas.data_models import ChatRequest, ChatResponse
from services.auth import get_business_id
from agent.graph import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    req: ChatRequest,
    business_id: str = Depends(get_business_id),
):
    """
    Send a message to the AI agent and get a response.

    The `business_id` comes from the JWT (via get_business_id dependency),
    NOT from the request body. This is the security boundary — the agent
    will only ever query data belonging to the authenticated user's business.
    """
    result = run_agent(req.message, business_id, req.response_mode)
    return ChatResponse(
        reply=result["reply"],
        agent_used=result.get("agent_used", "ceo_agent"),
        data=result.get("data"),
    )