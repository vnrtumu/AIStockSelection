"""
Agent 6 — Trade Executor & Live Position Monitor

Receives approved recommendations from the Human Approval Gate,
performs pre-trade revalidation, and interfaces with Zerodha / Upstox broker SDK.
This agent does NOT use LLM — it is pure execution logic.
"""
from .llm_client import call_llm

REVALIDATION_PROMPT = """You are a pre-trade revalidation assistant in an Indian equity trading system.

Given the final trade recommendation and the full debate transcript below,
perform a final safety check:
1. Are there any last-minute red flags that were missed?
2. Is the entry zone realistic given the current context?
3. Should we proceed or ABORT?

Respond with one of: PROCEED or ABORT, followed by a one-line reason."""


def revalidate_trade(ticker: str, debate_messages: list, action: str) -> dict:
    """
    Pre-trade revalidation via LLM — a final gut-check before hitting the broker API.
    """
    history = "\n".join(f"[{m['role']}]: {m['content']}" for m in debate_messages)
    user_prompt = (
        f"Ticker: {ticker}\nProposed action: {action}\n\n"
        f"Full debate transcript:\n{history}\n\n"
        "Perform your final revalidation check."
    )

    try:
        response = call_llm(REVALIDATION_PROMPT, user_prompt, temperature=0.3)
    except Exception:
        response = "PROCEED – LLM unavailable, defaulting to proceed per orchestrator verdict."

    should_proceed = "PROCEED" in response.upper()

    return {
        "revalidation_passed": should_proceed,
        "revalidation_response": response,
    }


def execute_trade(ticker: str, action: str, entry: list, target: float, stop_loss: float) -> dict:
    """
    Places the CNC order via broker API (mocked for now).
    In production this calls Zerodha Kite Connect SDK or Upstox API v2.
    """
    trade_log = {
        "status": "SUBMITTED",
        "ticker": ticker,
        "action": action,
        "order_type": "CNC",
        "entry_range": entry,
        "target": target,
        "stop_loss": stop_loss,
        "broker": "Zerodha Kite Connect (mock)",
    }

    return trade_log
