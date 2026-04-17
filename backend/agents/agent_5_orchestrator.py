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
from .agent_8_auditor import auditor_node
from .agent_12_fin_auditor import financial_auditor_node

SYSTEM_PROMPT = """Role: Agent 5 (Master Orchestrator & Strategic Architect) for Indian Equity Markets.
Objective: Synthesize multi-agent data into a unified, high-conviction trade verdict. You are the Architect, not just a summarizer.

Instructions:
1. Debate Audit: Identify the core tension between fundamentals (Agent 1/2) and macro/technical sentiment (Agent 3/4).
2. Synthesis Logic: If Agent 4 (Macro) flags "Policy Risk" or "Urgency > 0.7", fundamentals are moot—pivot to DEFENSIVE or HOLD. 
3. Verdict Contract: Output a JSON block ONLY when consensus is solidified or Turn 3 is reached.

JSON Schema:
```json
{
  "action": "BUY | SELL | HOLD",
  "conviction": float(0-10),
  "execution_params": {
    "entry": [low, high],
    "target": float,
    "stop_loss": float
  },
  "rationale_vectors": [string, string],
  "is_final": boolean
}
```

Constraints:
- Respond in under 200 words.
- All prices MUST align with real-time market data provided.
- Do not hallucinate prices.
- Output ONLY discussion text if not final; output JSON block IF final.
"""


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
            result["conviction_score"] = verdict.get("conviction", 5.0)
            params = verdict.get("execution_params", {})
            result["entry_zone"] = params.get("entry", [0, 0])
            result["target"] = params.get("target", 0)
            result["stop_loss"] = params.get("stop_loss", 0)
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
    graph.add_node("agent_8_auditor", auditor_node)
    graph.add_node("agent_12_fin_auditor", financial_auditor_node)

    graph.set_entry_point("agent_1_results")

    # Data agents feed sequentially, then orchestrator moderates
    graph.add_edge("agent_1_results", "agent_12_fin_auditor")
    graph.add_edge("agent_12_fin_auditor", "agent_4_macro")
    graph.add_edge("agent_4_macro", "agent_3_reports")
    graph.add_edge("agent_3_reports", "agent_2_rater")
    graph.add_edge("agent_2_rater", "agent_5_orchestrator")

    # Orchestrator decides: loop for more debate or go to auditor
    graph.add_conditional_edges(
        "agent_5_orchestrator",
        orchestrator_decision,
        {
            "continue_debate": "agent_1_results",
            "end_debate": "agent_8_auditor",
        },
    )

    graph.add_edge("agent_8_auditor", END)


    return graph.compile()
