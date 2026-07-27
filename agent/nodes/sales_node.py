import os
import json
from groq import Groq
from agent.state import BizPilotState
from agent.tools.sales_tools import SALES_TOOL_DISPATCH


_client = Groq(api_key=os.getenv("GROQ_API"))



TOOL_SELECT_PROMPT = """You are a tool router. Given a business question, return a JSON object with:
- "tool_name": one of the allowed tools
- "args": the arguments for that tool (always include business_id)
Allowed tools:
- get_orders_today(business_id)
- get_orders_by_range(business_id, start_date, end_date)
- get_top_products(business_id, limit)
- get_repeat_customers(business_id)
- get_profit_summary(business_id, start_date, end_date)
- get_payment_method_breakdown(business_id, start_date, end_date)
Return ONLY valid JSON. No explanation."""

def select_tool(state : BizPilotState)-> BizPilotState:
    
    """LLM picks which tool + args. One call, returns JSON."""
    
    message = f"business_id={state['business_id']}\nQuestion : {state['message']}"
    
    resp = _client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": TOOL_SELECT_PROMPT},
            {"role": "user", "content": message},
        ],
        temperature=0,
        max_tokens=150,
        response_format={"type": "json_object"},
    )
    parsed = json.loads(resp.choices[0].message.content)
    tool_name = parsed.get("tool_name")
    tool_args = parsed.get("args", {})
    
    
    if tool_name not in SALES_TOOL_DISPATCH:
        #safe fallback - dont crash the whole request over a bad ll response
        return {**state, "tool_name": "get_orders_today" , "tool_args": {}}
    
    return {**state, "tool_name": tool_name, "tool_args": tool_args}


def execute_tool(state : BizPilotState)-> BizPilotState:
    
    """Pure Python dispatch — NO LLM, deterministic."""
    handler  = SALES_TOOL_DISPATCH.get(state["tool_name"])  
    
    if handler is None:
        raise ValueError(f"Tool '{state['tool_name']}' not in allowlist")
    
    safe_args = {**state["tool_args"], "business_id" : state["business_id"]}
    
    result = handler(**safe_args)
    return{**state, "tool_result": result}

