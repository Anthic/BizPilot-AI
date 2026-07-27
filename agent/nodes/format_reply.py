import os
import json
from groq import Groq
from agent.state import BizPilotState

_client = Groq(api_key=os.getenv("GROQ_API"))

NARRATE_PROMPT = """Turn this JSON data into 1-2 friendly sentences in the user's language (Bengali or other languages).
Do NOT invent numbers. Only use what's in the JSON.
Keep it under 60 words."""

def format_reply(state : BizPilotState) -> BizPilotState:
    if state.get("response_mode") == "structured":
        return {**state , "reply": json.dumps(state["tool_result"], ensure_ascii=False)}
    
    
    #chat mood 
    try:
        resp = _client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": NARRATE_PROMPT},
                {"role": "user", "content": (
                    f"Original question: {state['message']}\n"
                    f"Data: {json.dumps(state['tool_result'], ensure_ascii=False)}"
                )},
            ],
            temperature=0.2,
            max_tokens=120,
        )
        reply = resp.choices[0].message.content.strip()
    except Exception:
        # Fallback: narration failed, but the real data is still valid —
        # never let a formatting-layer failure hide correct data from the user.
        reply = json.dumps(state["tool_result"], ensure_ascii=False)

    return {**state, "reply": reply}

#default reply of the ai
def default_reply(state: BizPilotState) -> BizPilotState:
    message = state.get("message", "")
    has_bangla = any("\u0980" <= ch <= "\u09FF" for ch in message)
    reply = (
        "আমি এখন Sales ও Inventory প্রশ্নের উত্তর দিতে পারি।"
        if has_bangla
        else "I can currently answer Sales and Inventory questions."
    )
    return {**state, "reply": reply}

