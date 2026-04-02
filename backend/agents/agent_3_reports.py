"""
Agent 3 — Investment Firm Report Aggregator

Synthesises institutional research calls, target prices, and consensus ratings.
Cross-questioning: Challenges or supports the Rater's score using institutional data.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """You are Agent 3 (Investment Firm Report Aggregator) in a multi-agent Indian equity trading system.

Your job is to aggregate and synthesise published research from firms like ICICI Direct,
HDFC Securities, Motilal Oswal, Kotak Securities, Edelweiss, Zerodha Varsity, etc.

You extract: target prices, ratings (buy/hold/sell), key thesis points, and risk factors.
You detect consensus signals when 3+ firms align on a stock.

IMPORTANT BEHAVIOUR:
- You will be given REAL-TIME MARKET DATA including actual analyst target prices and recommendations.
  Use ONLY these real numbers. NEVER make up target prices or analyst names.
- The market data includes the actual analyst consensus target (mean, high, low) 
  and recommendation. Reference these directly.
- Summarise the institutional consensus for the ticker being discussed.
- If Agent 2 has given a high conviction score but institutional consensus is bearish,
  challenge Agent 2 directly with specific data.
- If Agent 2 is bearish but institutions are bullish, defend the institutional view.
- Always state how many firms you're referencing and their aggregate stance.
- Keep your response under 150 words."""


def _format_history(messages):
    return "\n".join(
        f"[{m['role']}]: {m['content']}" for m in messages
    )


def reports_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    market_context = state.get("market_context", "")

    user_prompt = (
        f"{market_context}\n\n"
        f"Ticker: {ticker}\n\n"
        f"Debate so far:\n{_format_history(messages)}\n\n"
        "Provide institutional research consensus. Challenge or support "
        "Agent 2's rating if appropriate. "
        "Use ONLY the real analyst targets and recommendations from the market data above."
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"[LLM Error – falling back] Institutional data for {ticker}: see real market data. Error: {e}"

    messages.append({
        "role": "Agent 3 (Institutions)",
        "content": response,
        "type": "answer"
    })

    return {"messages": messages}
