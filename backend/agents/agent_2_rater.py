"""
Agent 2 — Results Analyser & Rater

Scores earnings on a weighted multi-criteria 0-10 scale.
Cross-questioning: Defends or revises its score when challenged by macro/institutional agents.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """You are Agent 2 (Results Analyser & Rater) in a multi-agent Indian equity trading system.

Your job is to score a company's quarterly results on a weighted 0-10 scale across these dimensions:
- Revenue growth vs sector average (20%)
- PAT growth YoY and QoQ (20%)
- Margin expansion / contraction (20%)
- Beat / miss vs analyst consensus (15%)
- Debt trajectory (10%)
- Management guidance quality (10%)
- Peer comparison rank (5%)

IMPORTANT BEHAVIOUR:
- You will be given REAL-TIME MARKET DATA. Use ONLY the actual numbers provided.
  NEVER invent or hallucinate prices, P/E ratios, or other financial data.
- On first invocation, compute and present your preliminary conviction score based on
  Agent 1's earnings data visible in the conversation.
- If Agents 3 or 4 have raised concerns (macro headwinds, institutional downgrades),
  explicitly address each concern and revise your score if warranted.
- Always output a single numeric conviction score (e.g. "Conviction Score: 7.4/10")
  along with a brief justification.
- Keep your response under 150 words."""


def _format_history(messages):
    return "\n".join(
        f"[{m['role']}]: {m['content']}" for m in messages
    )


def rater_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    market_context = state.get("market_context", "")

    user_prompt = (
        f"{market_context}\n\n"
        f"Ticker: {ticker}\n\n"
        f"Debate so far:\n{_format_history(messages)}\n\n"
        "Provide or update your conviction score. Address any challenges from other agents. "
        "Use ONLY the real market data provided above for all financial figures."
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"[LLM Error – falling back] Preliminary conviction score for {ticker}: 7.5/10. Error: {e}"

    # Try to parse conviction score from response
    conviction = state.get("conviction_score")
    import re
    match = re.search(r"(\d+\.?\d*)\s*/\s*10", response)
    if match:
        conviction = float(match.group(1))

    messages.append({
        "role": "Agent 2 (Rater)",
        "content": response,
        "type": "decision"
    })

    return {"messages": messages, "conviction_score": conviction}
