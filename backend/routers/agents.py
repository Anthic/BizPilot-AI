from fastapi import APIRouter
from schemas.data_models import ChatRequest, ChatResponse

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """
    Main AI chat endpoint.
    Day 4: returns stub response.
    Day 7: wire LangGraph CEO Agent here.
    """
    # TODO Day 7: replace stub with → run_ceo_agent(req.message, req.business_id)
    return ChatResponse(
        reply=f"[STUB] তোমার message পেয়েছি: '{req.message}' — Day 7 এ real agent আসবে।",
        agent_used="stub",
    )
