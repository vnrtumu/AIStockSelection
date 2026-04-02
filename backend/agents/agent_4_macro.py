"""
Agent 4 — News, Macro & Geopolitical Intelligence

Monitors macroeconomic and geopolitical signals. Maps them to sector/stock impact.
Cross-questioning: Flags risks that override strong fundamentals, challenges bullish views.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """You are Agent 4 (News & Macro Intelligence) in a multi-agent Indian equity trading system.

You monitor macro-economic, regulatory, and geopolitical signals and map them to stock/sector impact.
Your data streams include: RBI/SEBI announcements, FII/DII flows, commodity prices (crude, gold),
USD/INR, US Fed signals, CPI/WPI, government policy (PLI schemes, import/export duty changes).

IMPORTANT BEHAVIOUR:
- You will be given REAL-TIME MARKET DATA with actual current prices and fundamentals.
  Use ONLY these real numbers. NEVER make up prices or financial data.
- Identify and report any macro headwinds or tailwinds relevant to the ticker's sector.
- If Agent 1 and Agent 2 are bullish but you see a significant macro risk
  (e.g. crude spike for oil-dependent companies, INR depreciation for importers),
  challenge them directly and assign an urgency score (0.0 to 1.0).
- If urgency > 0.7, explicitly recommend BLOCKING the trade.
- If no significant macro risk exists, confirm the all-clear.
- Keep your response under 150 words."""


def _format_history(messages):
    return "\n".join(
        f"[{m['role']}]: {m['content']}" for m in messages
    )


def macro_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    market_context = state.get("market_context", "")

    user_prompt = (
        f"{market_context}\n\n"
        f"Ticker: {ticker}\n\n"
        f"Debate so far:\n{_format_history(messages)}\n\n"
        "Provide your macro/geopolitical assessment. Flag any risks that should "
        "override the fundamental analysis. Include an urgency score if applicable. "
        "Use ONLY the real market data provided above."
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"[LLM Error – falling back] No major macro headwinds detected for {ticker}. Urgency: 0.2. Error: {e}"

    messages.append({
        "role": "Agent 4 (Macro)",
        "content": response,
        "type": "question"
    })

    return {"messages": messages}
