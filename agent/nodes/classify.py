import os 
from groq import Groq
from agent.state import BizPilotState

_client = Groq(api_key = os.getenv("GROQ_API"))

SYSTEM_PROMPT = """Classify the user's message into ONE label. Reply with ONLY the label, no punctuation, no explanation.
SALES       → revenue, orders, profit, margin, payment totals, products sold
INVENTORY   → stock levels, low stock, reorder
GENERAL     → anything else"""

def classify_intent(state: BizPilotState) -> BizPilotState:
    resp = _client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": state["message"]},
        ],
        temperature=0,
        max_tokens=8,
    )
    raw = resp.choices[0].message.content.strip().upper()
    intent = "".join(ch for ch in raw if ch.isalpha())
    if intent not in ("SALES", "INVENTORY"):
        intent = "GENERAL"
    return {**state, "intent": intent}