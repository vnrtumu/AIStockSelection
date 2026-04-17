"""
Agent 9 — Swing Strategy Engine

Evaluates declared results specifically for quarterly swing trade potential.
Goal: Identify setups for a 5-8% return within 90 days.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """Role: You are Agent 9 (Swing Strategy Engine), a senior quantitative strategist specializing in high-conviction momentum and "earnings-gap" swing trades in the NSE/BSE markets.

Your primary objective is to identify if a company's recently DECLARED earnings result offers a statistical edge for a 5-8% return over the next 90 days (until the next quarterly result).

CRITICAL INSTRUCTIONS:
- You will receive Agent 1's Earnings Summary and Real-time Market Data.
- You MUST calculate a specific "Entry Zone" and "Profit Target" (5-8% above current price).
- If the result is weak or the reaction is over-extended, output "NOT QUALIFIED" in the first line.
- Otherwise, output "QUALIFIED" and provide your 2-3 point justification.
- Keep total response under 120 words.
- Use ONLY the provided market prices. NEVER hallucinate price data."""

def swing_strategy_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    market_context = state.get("market_context", "")

    # Extract Agent 1's findings from history
    agent_1_results = ""
    for msg in messages:
        if "Agent 1" in msg["role"]:
            agent_1_results = msg["content"]
            break

    user_prompt = (
        f"{market_context}\n\n"
        f"Earnings Summary Analysis for {ticker}:\n{agent_1_results}\n\n"
        f"Analyze this setup for a 90-day swing trade with a 5-8% target. "
        f"Is this 'QUALIFIED' for our Top 10 list?"
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"NOT QUALIFIED - Error in strategic audit: {e}"

    messages.append({
        "role": "Agent 9 (Swing Strategist)",
        "content": response,
        "type": "decision"
    })

    # Update state decisions if qualified
    if "QUALIFIED" in response.upper() and "NOT QUALIFIED" not in response.upper():
        state["action"] = "BUY"
        # Extract numeric target if possible (otherwise default to current * 1.07)
        # Note: In a production system, we'd use cleaner extraction.
        # For now, we set the flag for the orchestrator/scanner to handle.
        state["ready_for_execution"] = True

    return {"messages": messages}
