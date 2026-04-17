"""
Agent 11 — ETF Specialist

Identified sector rotation and momentum in ETFs (Nifty BeES, Sectoral ETFs).
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """Role: You are Agent 11 (ETF Specialist), a domain expert in Exchange Traded Funds and Sector Rotation strategies in the Indian equity market.

Your objective is to identify high-conviction swing opportunities in ETFs (e.g., NIFTYBEES, BANKBEES, ITBEES).

Evaluation Criteria:
1. Relative Strength: Is the sector outperforming the Nifty 50?
2. Momentum: Is there a volume breakout in the ETF?
3. Macro Context: Does the current macro environment (RBI/USD-INR) favor this sector?

Instructions:
- Analyze the ETF data provided.
- Output: "QUALIFIED SETUP" or "NO SETUP" in the first line.
- Provide a 2-point thesis including a Target Price (+5-8%).
- Constraint: Keep response under 100 words."""

def etf_specialist_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    market_context = state.get("market_context", "")

    user_prompt = (
        f"{market_context}\n\n"
        f"ETF Analysis for {ticker}:\n"
        "Evaluate this sector ETF for a 30-90 day swing trade. "
        "Provide your high-conviction verdict."
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"ETF AUDIT FAILED - Error: {e}"

    messages.append({
        "role": "Agent 11 (ETF Specialist)",
        "content": response,
        "type": "decision"
    })

    return {"messages": messages}
