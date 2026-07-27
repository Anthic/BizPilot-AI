import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from fastapi import APIRouter
from schemas.data_models import ChatRequest, ChatResponse
from agent.graph import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    result = run_agent(req.message, req.business_id, req.response_mode)
    return ChatResponse(reply = result["reply"], agent_used= result["agent_used"])

