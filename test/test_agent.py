"""
Day 7 Agent End-to-End Test Suite
Run: python test/test_agent.py
"""

import os
import sys
from pathlib import Path

# Ensure root directory AND backend directory are on python path
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "backend"))

from dotenv import load_dotenv
load_dotenv(dotenv_path=ROOT_DIR / ".env")

from agent.nodes.classify import classify_intent
from agent.graph import run_agent
from services.supabase import get_client


def get_or_create_test_business():
    """Helper to ensure a test business exists in Supabase DB."""
    admin = get_client()
    res = admin.table("businesses").select("id").limit(1).execute()
    if res.data:
        return res.data[0]["id"]
    
    # Create temporary business if none exists
    new_biz = admin.table("businesses").insert({"name": "Test Shop", "currency": "BDT"}).execute().data[0]
    return new_biz["id"]


def test_intent_classification():
    print("\n--- 1. Testing Intent Classifier ---")
    test_cases = [
        ("আজকে কত বিক্রি হয়েছে?", "SALES"),
        ("What is my total revenue this week?", "SALES"),
        ("আমাদের স্টক কেমন আছে?", "INVENTORY"),
        ("Hello, who are you?", "GENERAL"),
    ]

    for msg, expected in test_cases:
        state = {"message": msg, "business_id": "test", "response_mode": "chat", "intent": "", "tool_name": None, "tool_args": None, "tool_result": None, "reply": ""}
        res = classify_intent(state)
        classified = res["intent"]
        print(f"Message: '{msg}' -> Classified: {classified} (Expected: {expected})")
        assert classified == expected, f"Expected {expected}, got {classified}"
    print("✅ Intent Classification Passed!")


def test_agent_structured_mode(business_id: str):
    print("\n--- 2. Testing Agent (Structured Mode) ---")
    query = "Today's sales total"
    result = run_agent(message=query, business_id=business_id, response_mode="structured")
    
    print(f"Query: {query}")
    print(f"Agent Used: {result['agent_used']}")
    print(f"Structured Reply: {result['reply']}")
    
    assert result["agent_used"] != "error", "Agent execution returned an error state!"
    assert "total_revenue" in result["reply"] or "date" in result["reply"], "Expected structured JSON output in reply!"
    print("✅ Agent Structured Mode Passed!")


def test_agent_chat_mode(business_id: str):
    print("\n--- 3. Testing Agent (Chat Mode - Natural Language) ---")
    query = "আজকে কত বিক্রি হয়েছে?"
    result = run_agent(message=query, business_id=business_id, response_mode="chat")
    
    print(f"Query: {query}")
    print(f"Agent Used: {result['agent_used']}")
    print(f"Natural Language Reply: {result['reply']}")
    
    assert result["agent_used"] != "error", "Agent execution returned an error state!"
    assert len(result["reply"]) > 0, "Reply should not be empty!"
    print("✅ Agent Chat Mode Passed!")


def main():
    print("🚀 Starting Day 7 Agent Test Suite...")
    try:
        biz_id = get_or_create_test_business()
        print(f"Using Test Business ID: {biz_id}")
        
        test_intent_classification()
        test_agent_structured_mode(biz_id)
        test_agent_chat_mode(biz_id)
        
        print("\n🎉 ALL DAY 7 AGENT TESTS PASSED SUCCESSFULLY!")
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
