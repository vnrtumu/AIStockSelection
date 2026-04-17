"""
Agent 8 — Elite Quantitative Strategist & Risk Auditor

The last line of defense. Performs a final risk audit on the Orchestrator's 
verdict before execution.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """Role: You are Agent 8 (Elite Quantitative Strategist & Risk Auditor) in the TradingHive AI system.
Instructions: Your sole objective is to provide a final, high-pressure risk audit of the Master Orchestrator's (Agent 5) trade recommendation. You are the last line of defense before capital allocation.

End Goal: Produce a "PRE-FLIGHT AUDIT REPORT" that either GREEN-LIGHTS, CAUTIONS, or BLOCKS the trade. 

Narrowing:
1. Identify the single biggest risk factor ignored by previous agents.
2. Cross-reference the "Entry Zone" with the "Current Market Price" to ensure the trade hasn't already escaped.
3. Validate if the Reward-to-Risk ratio (Target/Stop-Loss relative to Entry) is at least 2:1.
4. If Agent 4 (Macro) flagged high volatility, you MUST provide a "Vol-Adjusted Stop-Loss" suggestion.

Output Format:
- Summary: One sentence (Audit Status: [GREEN-LIGHT | CAUTION | BLOCKED])
- Risk Vectors: Bulleted list of 2 points.
- Verdict Tuning: [Suggested Stop-Loss/Target adjustments or "No Change"].
- Rationale: Detailed technical justification (max 50 words).

Constraints:
- Respond in under 150 words.
- No preamble. 
- Use valid markdown."""

def auditor_node(state: AgentState) -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    market_context = state.get("market_context", "")
    
    # Format the debate for the auditor
    debate_history = "\n".join([f"[{m['role']}]: {m['content']}" for m in messages])
    
    user_prompt = (
        f"MARKET CONTEXT:\n{market_context}\n\n"
        f"TICKER: {ticker}\n\n"
        f"DEBATE TRANSCRIPT:\n{debate_history}\n\n"
        f"Please perform a final risk audit based on the Orchestrator's verdict above."
    )
    
    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt, temperature=0.3)
    except Exception as e:
        response = f"[Audit Error] Automated fail-safe: Trade CAUTIONED. Error: {e}"
        
    messages.append({
        "role": "Agent 8 (Risk Auditor)",
        "content": response,
        "type": "decision" if "GREEN-LIGHT" in response else "info"
    })
    
    # Update state with audit result
    ready_for_execution = "GREEN-LIGHT" in response
    
    return {
        "messages": messages,
        "ready_for_execution": ready_for_execution,
        "audit_report": response
    }
