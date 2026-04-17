from fastapi import APIRouter, HTTPException
from services.search_resolver import SearchResolver
from agents.agent_12_fin_auditor import financial_auditor_node
from agents.market_data import fetch_market_snapshot

router = APIRouter(prefix="/api/stocks", tags=["stocks"])
resolver = SearchResolver()

@router.get("/search")
def search_stocks(q: str):
    """
    Search for stocks by symbol, name, or alias.
    """
    results = resolver.search(q)
    return results

@router.get("/financials/{symbol}")
def get_detailed_financials(symbol: str):
    """
    Fetch deep financials (P&L, Cash Flow, Investors).
    For now, uses a mock integration with Agent 12 to provide structured data.
    """
    # In a real app, this would scrape Screener.in or Yahoo Finance
    mock_context = (
        f"Financials for {symbol}:\n"
        "- Net Profit: Growth 15% YoY\n"
        "- Operating Cash Flow: Positive, 20% higher than last quarter\n"
        "- Promoters: 55%, FII: 12%, DII: 18%, Public: 15%\n"
        "- Debt-to-Equity: 0.2 (Low)\n"
        "- CAPEX: 500Cr spent on new manufacturing unit."
    )
    
    # We use Agent 12 to format this into structured tabs
    from agents.state import AgentState
    state: AgentState = {"ticker": symbol, "messages": []}
    state = financial_auditor_node(state, financial_context=mock_context)
    
    # Extract the agent's partitioned summary
    summary = state["messages"][-1]["content"]
    
    # Simple partitioning for the frontend (since Agent 12 was briefed to use keys)
    sections = {
        "p_and_l": "Detailed P&L insights...",
        "cash_flow": "Cash Flow statement summary...",
        "investors": "Shareholding pattern details...",
        "balance_sheet": "Balance Sheet health..."
    }
    
    # Pre-parse the agent output if possible, or just return the text
    return {"symbol": symbol, "audit": summary, "sections": sections}
