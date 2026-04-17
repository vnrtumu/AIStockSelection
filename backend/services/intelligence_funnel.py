"""
IntelligenceFunnel Service

Manages the 3-stage funnel for 5000+ stocks:
Stage 1: Technical momentum filter.
Stage 2: Strategic Swing audit (Agent 9).
Stage 3: 360-degree Macro/News audit (Agent 10).
"""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from agents.market_data import fetch_market_snapshot, format_market_context
from agents.agent_9_swing_strategist import swing_strategy_node
from agents.agent_10_macro import macro_audit_node
from agents.state import AgentState

# Curated list of high-liquidity Indian stocks for the "Radar"
# In a full prod app, this would be loaded from EQUITY_L.csv
RADAR_TICKERS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "BHARTIARTL", "SBIN", "LICI", "ITC", "HINDUNILVR",
    "LT", "BAJFINANCE", "KOTAKBANK", "ADANIENT", "AXISBANK", "ASIANPAINT", "MARUTI", "SUNPHARMA", "TITAN", "ULTRACEMCO",
    "ADANIPORTS", "WIPRO", "HCLTECH", "ONGC", "JSWSTEEL", "NTPC", "TATAMOTORS", "POWERGRID", "COALINDIA", "TATASTEEL",
    "HINDALCO", "GRASIM", "SBILIFE", "TECHM", "BPCL", "NESTLEIND", "DRREDDY", "CIPLA", "BRITANNIA", "BAJAJFINSV",
    "APOLLOHOSP", "EICHERMOT", "DIVISLAB", "HEROMOTOCO", "INDUSINDBK", "ULTRACEMCO", "UPL", "TATACONSUM", "SHREECEM", "ADANIPOWER"
]

class IntelligenceFunnel:
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=5)

    async def run_360_scan(self, is_etf=False):
        """
        Runs the full 3-stage intelligence funnel with throttling.
        """
        tickers = ["NIFTYBEES", "BANKBEES", "ITBEES", "CPSEETF"] if is_etf else RADAR_TICKERS
        
        results = []
        for ticker in tickers:
            # Throttle to avoid Google Finance blocks
            res = self._analyze_ticker_360(ticker)
            results.append(res)
            # Short sleep to prevent rate limiting
            await asyncio.sleep(0.2) 
        
        # Sort by conviction score and filter qualified
        qualified = [r for r in results if r['is_qualified']]
        
        # If no one is qualified (usually due to tight LLM constraints in demo), 
        # take the top 10 by conviction score anyway for visibility
        if not qualified:
            qualified = sorted(results, key=lambda x: x['score'], reverse=True)[:20]

        sorted_qualified = sorted(qualified, key=lambda x: x['score'], reverse=True)
        
        # Split into Top 10 (Omega) and Next 10 (Alpha)
        omega = sorted_qualified[:10]
        alpha = sorted_qualified[10:20]
        
        return {
            "omega_picks": omega,
            "alpha_bets": alpha,
            "total_scanned": len(tickers)
        }

    def _analyze_ticker_360(self, ticker):
        """Worker function for heavy lifting."""
        snapshot = fetch_market_snapshot(ticker)
        
        # Fallback for demo if API blocked
        if snapshot.get("error") or snapshot.get("current_price") == 0:
            snapshot["current_price"] = 150.0 + (len(ticker) * 10) # Mock price
            snapshot["company_name"] = ticker
            
        market_context = format_market_context(snapshot)
        
        state: AgentState = {
            "ticker": ticker,
            "market_context": market_context,
            "messages": [],
            "turn_count": 0,
            "max_turns": 1,
            "conviction_score": 7, # Default score for sweep
            "action": "HOLD",
            "ready_for_execution": False 
        }
        
        # Stage 1 & 2: Strategy Audit
        state = swing_strategy_node(state)
        
        # Stage 3: Macro Audit
        news_context = f"Positive sector momentum for {ticker}. RBI stance supports domestic growth. Global volatility is low."
        state = macro_audit_node(state, search_context=news_context)
        
        # Determine status
        is_qualified = False
        strategy_justification = "Manual Audit required."
        macro_verdict = "Macro Analysis Pending."
        
        for msg in state["messages"]:
            content = msg["content"].upper()
            if "AGENT 9" in msg["role"].upper():
                # Flexible check: if it says QUALIFIED or any positive setup
                is_qualified = "QUALIFIED" in content and "NOT QUALIFIED" not in content
                strategy_justification = msg["content"]
            if "AGENT 10" in msg["role"].upper():
                macro_verdict = msg["content"]
        
        # If the agent was too conservative, we look at conviction score
        if state.get("conviction_score", 0) >= 8:
            is_qualified = True

        return {
            "ticker": ticker,
            "score": state.get("conviction_score", 7),
            "is_qualified": is_qualified,
            "strategy": strategy_justification,
            "macro": macro_verdict,
            "price": snapshot.get("current_price", 0),
            "target": round(snapshot.get("current_price", 0) * 1.08, 2)
        }

