"""
Agent 5 — Master Orchestrator & Stock Selector

The moderator of the multi-agent debate. Decides when consensus is reached,
injects cross-questioning prompts, and produces the final trade recommendation.
"""
import re
import json
from langgraph.graph import StateGraph, END
from .state import AgentState
from .llm_client import call_llm
from .agent_1_results import results_node
from .agent_2_rater import rater_node
from .agent_3_reports import reports_node
from .agent_4_macro import macro_node

SYSTEM_PROMPT = """You are Agent 5 (Master Orchestrator & Stock Selector) in a multi-agent Indian equity trading system.

You are the MODERATOR. You have just received inputs from all 4 data agents in the debate transcript below.
Your job:

1. Summarise the key agreements and disagreements between agents.
2. If there are unresolved conflicts, identify them and explain what needs another round of debate.
3. If consensus exists (or max debate turns reached), produce your FINAL VERDICT as a JSON block:

```json
{
  "action": "BUY" or "SELL" or "HOLD",
  "conviction_score": <float 0-10>,
  "entry_zone": [<low>, <high>],
  "target": <float>,
  "stop_loss": <float>,
  "holding_period_days": <int>,
  "rationale": "<brief summary>"
}
```

IMPORTANT:
- You will be given REAL-TIME MARKET DATA with actual current prices.
  ALL prices in your verdict (entry_zone, target, stop_loss) MUST be based on the
  ACTUAL current market price provided. NEVER hallucinate or make up prices.
- Entry zones should be realistic ranges around the current price (within 2-5%).
- Targets should be based on analyst consensus targets from the data.
- Stop-losses should be 5-10% below the entry zone.
- If Agent 4 flagged urgency > 0.7, you MUST downgrade or HOLD regardless of fundamentals.
- Only output the JSON block when you are rendering a FINAL decision. Otherwise output discussion text.
- Keep your response under 250 words."""


def _format_history(messages):
    return "\n".join(
        f"[{m['role']}]: {m['content']}" for m in messages
    )


def _parse_verdict(text):
    """Try to extract the JSON verdict block from the orchestrator's LLM response."""
    # Look for ```json ... ``` blocks first
    json_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass
    # Fallback: look for raw { ... } block
    brace_match = re.search(r"\{[^{}]*\"action\"[^{}]*\}", text, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass
    return None


def orchestrator_decision(state: AgentState) -> str:
    if state.get("turn_count", 0) >= state.get("max_turns", 3):
        return "end_debate"
    # If orchestrator already marked ready_for_execution, end early
    if state.get("ready_for_execution", False):
        return "end_debate"
    return "continue_debate"


def orchestrator_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    turn = state.get("turn_count", 0) + 1
    is_final = turn >= state.get("max_turns", 3)
    market_context = state.get("market_context", "")

    if is_final:
        directive = (
            "This is the FINAL turn. You MUST produce your verdict as a JSON block now. "
            "Summarise the debate and render your decision. "
            "CRITICAL: All prices in your JSON (entry_zone, target, stop_loss) MUST be "
            "based on the REAL current market price in the data above."
        )
    else:
        directive = (
            "Summarise the current state of the debate. Identify any conflicts that need "
            "another round of cross-questioning. Do NOT produce a final JSON verdict yet."
        )

    user_prompt = (
        f"{market_context}\n\n"
        f"Ticker: {ticker}\n\n"
        f"Debate transcript:\n{_format_history(messages)}\n\n"
        f"{directive}"
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt, temperature=0.5)
    except Exception as e:
        response = (
            f"[LLM Error – falling back] Consensus for {ticker}: HOLD. "
            f"Unable to produce accurate verdict. Error: {e}"
        )

    msg_type = "decision" if is_final else "info"
    messages.append({
        "role": "Agent 5 (Orchestrator)",
        "content": response,
        "type": msg_type
    })

    result = {"messages": messages, "turn_count": turn}

    # If final turn, try to parse the verdict JSON for structured state
    if is_final:
        verdict = _parse_verdict(response)
        if verdict:
            result["action"] = verdict.get("action", "HOLD")
            result["conviction_score"] = verdict.get("conviction_score", 5.0)
            result["entry_zone"] = verdict.get("entry_zone", [0, 0])
            result["target"] = verdict.get("target", 0)
            result["stop_loss"] = verdict.get("stop_loss", 0)
        else:
            # Fallback defaults
            result["action"] = "HOLD"
            result["conviction_score"] = state.get("conviction_score", 5.0)
            result["entry_zone"] = [0, 0]
            result["target"] = 0
            result["stop_loss"] = 0
        result["ready_for_execution"] = True

    return result


def build_trading_graph():
    """
    Compiles the 6-agent cross-questioning system using LangGraph's StateGraph.
    Flow: Agent1 -> Agent4 -> Agent3 -> Agent2 -> Agent5 (loop or END)
    """
    graph = StateGraph(AgentState)

    graph.add_node("agent_1_results", results_node)
    graph.add_node("agent_2_rater", rater_node)
    graph.add_node("agent_3_reports", reports_node)
    graph.add_node("agent_4_macro", macro_node)
    graph.add_node("agent_5_orchestrator", orchestrator_node)

    graph.set_entry_point("agent_1_results")

    # Data agents feed sequentially, then orchestrator moderates
    graph.add_edge("agent_1_results", "agent_4_macro")
    graph.add_edge("agent_4_macro", "agent_3_reports")
    graph.add_edge("agent_3_reports", "agent_2_rater")
    graph.add_edge("agent_2_rater", "agent_5_orchestrator")

    # Orchestrator decides: loop for more debate or end
    graph.add_conditional_edges(
        "agent_5_orchestrator",
        orchestrator_decision,
        {
            "continue_debate": "agent_1_results",
            "end_debate": END,
        },
    )

    return graph.compile()
