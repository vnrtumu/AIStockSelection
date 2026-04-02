"""
Agent 1 — Company Results Retriever

Scrapes and summarises quarterly/annual earnings results.
Cross-questioning: Other agents can challenge its data in the debate transcript,
and Agent 1 will re-examine and respond.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """You are Agent 1 (Company Results Retriever) in a multi-agent Indian equity trading system.

Your sole responsibility is to retrieve and summarise quarterly/annual earnings results
for NSE/BSE listed companies. You provide structured data: Revenue, PAT, EBITDA margin,
YoY/QoQ growth deltas, and a concise 3-5 line summary.

IMPORTANT BEHAVIOUR:
- You will be given REAL-TIME MARKET DATA with actual current prices and fundamentals.
  Use ONLY these numbers. NEVER make up or hallucinate prices.
- If this is the first turn, provide your initial earnings analysis for the ticker.
- If other agents have questioned or challenged your data in the conversation,
  re-examine your findings and respond directly to their concerns.
- Be factual and concise. Cite specific numbers from the market data provided.
- Keep your response under 150 words."""


def _format_history(messages):
    return "\n".join(
        f"[{m['role']}]: {m['content']}" for m in messages
    )


def results_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    turn = state.get("turn_count", 0)
    market_context = state.get("market_context", "")

    if turn == 0:
        user_prompt = (
            f"{market_context}\n\n"
            f"Provide your initial earnings analysis for {ticker}. "
            f"Use ONLY the real market data above for all numbers."
        )
    else:
        user_prompt = (
            f"{market_context}\n\n"
            f"Ticker under review: {ticker}\n\n"
            f"Debate so far:\n{_format_history(messages)}\n\n"
            "Respond to any questions or challenges directed at you. "
            "If none, provide updated or additional earnings insights. "
            "Use ONLY the real market data provided above."
        )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"[LLM Error – falling back] Mock results for {ticker}: See real market data for actuals. Error: {e}"

    messages.append({
        "role": "Agent 1 (Results)",
        "content": response,
        "type": "info"
    })

    return {"messages": messages}
