"""
Agent 12 — Financial Auditor

Analyzes detailed financial statements (P&L, Cash Flow, Shareholding).
Provides structured JSON-like summaries for the frontend dashboard.
"""
from .state import AgentState
from .llm_client import call_llm

SYSTEM_PROMPT = """Role: You are Agent 12 (Financial Auditor), a forensic accountant and equity research analyst.

Your objective is to summarize complex financial data into a clean, investor-ready format for four specific tabs:
1. P&L: Revenue growth, EBITDA margins, and Net Profit trends.
2. CASH FLOW: Operating vs. Financing cash flows (look for major CAPEX).
3. INVESTORS: Summary of shareholding patterns (Promoter, FII, DII, Public).
4. BALANCE SHEET: High-level Debt-to-Equity and Asset quality.

Instructions:
- Analyze the provided raw financial context.
- Output a structured summary for EACH of the 4 categories.
- Highlight any "Red Flags" (e.g., negative CFO while profit is high).
- Tone: Cold, analytical, and concise.
- Constraint: Keep each section under 60 words."""

def financial_auditor_node(state: AgentState, financial_context: str = "") -> AgentState:
    ticker = state.get("ticker", "UNKNOWN")
    messages = list(state.get("messages", []))
    
    user_prompt = (
        f"Deep Financial Data for {ticker}:\n"
        f"Source Context (P&L, CF, Balance Sheet):\n{financial_context}\n\n"
        "Summarize these statements specifically for the 'Investor Due-Diligence' tabs."
    )

    try:
        response = call_llm(SYSTEM_PROMPT, user_prompt)
    except Exception as e:
        response = f"FINANCIAL AUDIT FAILED - Context Error: {e}"

    messages.append({
        "role": "Agent 12 (Financial Auditor)",
        "content": response,
        "type": "analysis"
    })

    return {"messages": messages}
