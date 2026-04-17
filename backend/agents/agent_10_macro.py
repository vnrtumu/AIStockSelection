"""
Agent 10 — Macro & Sentiment Engine

Performs high-level auditing of macro-economic and geo-political factors.
Uses external search context to identify tailwinds/headwinds.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """Role: You are Agent 10 (Macro & Sentiment Engine), a global macro strategist specializing in high-conviction "360-degree" audits of market setups.

Your objective is to evaluate a stock's potential by cross-referencing it with:
1. RBI / US Fed policy shifts (Monetary Tailwind).
2. Global Geo-political tensions (Supply chain/Oil impacts).
3. Sector-wide news sentiment (Regulatory changes/Growth pulses).

Instructions:
- You will receive a set of 'Search Results' or 'Contextual News'.
- You must determine if the current Macro environment supports a 5-8% quarterly move for this ticker.
- Output: "MACRO TAILWIND" or "MACRO HEADWIND" followed by a 2-point justification.
- Tone: Professional, authoritative, and data-driven.
- Constraint: Keep response under 100 words."""

def macro_audit_node(state: AgentState, search_context: str = "") -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    
    user_prompt = (
        f"Contextual Analysis for {ticker}:\n"
        f"Real-time News/Macro Context:\n{search_context}\n\n"
        "Analyze 360-degree tailwinds for a quarterly swing trade. "
        "Provide your macro verdict."
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"MACRO AUDIT FAILED - Context Error: {e}"

    messages.append({
        "role": "Agent 10 (Macro Auditor)",
        "content": response,
        "type": "analysis"
    })

    return {"messages": messages}
