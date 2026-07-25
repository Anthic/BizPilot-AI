from typing import TypedDict, Optional

class BizPilotState(TypedDict) :
    message: str
    business_id: str
    response_mode: str          # "chat" | "structured"
    intent: str                 # "SALES" | "INVENTORY" | "GENERAL"
    tool_name: Optional[str]    # which tool was selected
    tool_args: Optional[dict]   # args for that tool
    tool_result: Optional[dict] # raw output from Python tool
    reply: str                  # final answer to user
    