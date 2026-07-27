import logging
from langgraph.graph import StateGraph, END
from agent.state import BizPilotState
from agent.nodes.classify import classify_intent
from agent.nodes.sales_node import select_tool, execute_tool
from agent.nodes.format_reply import format_reply, default_reply
from services.supabase import get_client
import traceback


logger = logging.getLogger(__name__)

def route_intent(state : BizPilotState) -> str:
    return state['intent']  # "SALES" | "INVENTORY" | "GENERAL"

def build_graph():
    graph = StateGraph(BizPilotState)
    
    
    #nodes add
    graph.add_node("classify", classify_intent)
    graph.add_node("select_tool", select_tool)
    graph.add_node("execute_tool", execute_tool)
    graph.add_node("format_reply", format_reply)
    graph.add_node("default_reply", default_reply)
    
    #edges add
    graph.set_entry_point("classify")
    graph.add_conditional_edges("classify", route_intent, {
        "SALES":     "select_tool",
        "INVENTORY": "default_reply",   
        "GENERAL":   "default_reply",
    })
    graph.add_edge("select_tool",  "execute_tool")
    graph.add_edge("execute_tool", "format_reply")
    graph.add_edge("format_reply", END)
    graph.add_edge("default_reply", END)
    return graph.compile()


# Singleton — compile once, reuse
bizpilot_graph = build_graph()

def run_agent(message: str, business_id: str, response_mode: str = "chat") -> dict:
    try:
        result = bizpilot_graph.invoke({
            "message": message,
            "business_id": business_id,
            "response_mode": response_mode,
            "intent": "",
            "tool_name": None,
            "tool_args": None,
            "tool_result": None,
            "reply": "",
        })
        try:
            get_client().table("audit_log").insert({
                "business_id": business_id,
                "actor": "agent",
                "action": result.get("tool_name") or "classify_only",
                "details_json": {"intent": result.get("intent"), "response_mode": response_mode},
            }).execute()
        except Exception as audit_err:
            logger.warning(f"aduit_log insert failed: {audit_err}")

        return {"reply": result["reply"], "agent_used": result.get("tool_name") or "ceo_agent"}
    
    except Exception as e:
        print(f"\n Agent execution stack trace:\n")  
        traceback.print_exc()
        print("\n")
        return {
            "reply": "Sorry, I couldn't process that right now. Please try again.",
            "agent_used": "error",
        }