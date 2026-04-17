from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

from agents.agent_7_calendar import get_calendar_events
from agents.market_data import fetch_market_snapshot, format_market_context
from agents.agent_1_results import results_node
from agents.agent_2_rater import rater_node
from agents.agent_9_swing_strategist import swing_strategy_node
from agents.state import AgentState
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter(prefix="/api/calendar", tags=["calendar"])

@router.get("/events")
def get_events():
    """Returns the list of upcoming and declared earnings."""
    try:
        events = get_calendar_events()
        return {"status": "success", "events": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze/{ticker}")
def analyze_result(ticker: str):
    """
    Isolated pipeline to quickly generate a result highlight and rating.
    Uses Agent 1 (Results) and Agent 2 (Rater) in sequence.
    """
    try:
        # 1. Fetch real-time market data
        snapshot = fetch_market_snapshot(ticker)
        market_context = format_market_context(snapshot)

        # 2. Initialize isolated state
        state: AgentState = {
            "ticker": ticker,
            "market_context": market_context,
            "messages": [],
            "turn_count": 0,
            "max_turns": 1,
            "conviction_score": None,
            "entry_zone": None,
            "target": None,
            "stop_loss": None,
            "action": None,
            "ready_for_execution": False 
        }

        # 3. Pass to Agent 1 for Highlights
        state = results_node(state)

        # 4. Pass to Agent 2 for Rating
        state = rater_node(state)

        # 5. Pass to Agent 9 for Strategy (Entry/Exit)
        state = swing_strategy_node(state)

        # 6. Extract responses
        highlights = ""
        rating_text = ""
        swing_justification = ""
        is_swing_qualified = False
        score = state.get("conviction_score", "N/A")

        for msg in state["messages"]:
            if "Results" in msg["role"]:
                highlights = msg["content"]
            elif "Rater" in msg["role"]:
                rating_text = msg["content"]
            elif "Agent 9" in msg["role"]:
                swing_justification = msg["content"]
                is_swing_qualified = "QUALIFIED" in msg["content"].upper() and "NOT QUALIFIED" not in msg["content"].upper()

        return {
            "status": "success",
            "ticker": ticker,
            "highlights": highlights,
            "rating_text": rating_text,
            "score": score,
            "is_swing_qualified": is_swing_qualified,
            "swing_justification": swing_justification,
            "current_price": snapshot.get("current_price", 0),
            "target_price": round(snapshot.get("current_price", 0) * 1.0725, 2) if snapshot.get("current_price") else 0
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@router.post("/swing-scanner")
async def run_swing_scanner():
    """
    Scans recent 'Declared' results and identifies the Top 10 swing trades.
    Uses parallel execution for Agent 1, 2, and 9.
    """
    try:
        # 1. Get calendar events
        events = get_calendar_events()
        declared_events = [e for e in events if e['status'] == 'Declared'][:15]
        
        if not declared_events:
            return {"status": "success", "top_10": [], "message": "No declared results found to scan."}

        # 2. Define worker function for individual ticker analysis
        def analyze_ticker_for_swing(ticker):
            snapshot = fetch_market_snapshot(ticker)
            market_context = format_market_context(snapshot)
            
            state: AgentState = {
                "ticker": ticker,
                "market_context": market_context,
                "messages": [],
                "turn_count": 0,
                "max_turns": 1,
                "conviction_score": 0,
                "action": "HOLD",
                "ready_for_execution": False 
            }
            
            # Sequence: Results -> Rater -> Swing Strategist
            state = results_node(state)
            state = rater_node(state)
            state = swing_strategy_node(state)
            
            # Extract score and status
            is_qualified = False
            justification = ""
            for msg in reversed(state["messages"]):
                if "Agent 9" in msg["role"]:
                    is_qualified = "QUALIFIED" in msg["content"].upper() and "NOT QUALIFIED" not in msg["content"].upper()
                    justification = msg["content"]
                    break
            
            return {
                "ticker": ticker,
                "score": state.get("conviction_score", 0),
                "is_qualified": is_qualified,
                "justification": justification,
                "current_price": snapshot.get("current_price", 0),
                "target_price": round(snapshot.get("current_price", 0) * 1.07, 2) if snapshot.get("current_price") else 0
            }

        # 3. Execute in parallel using ThreadPoolExecutor to handle the blocking LLM calls
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as pool:
            tasks = [loop.run_in_executor(pool, analyze_ticker_for_swing, event['ticker']) for event in declared_events]
            results = await asyncio.gather(*tasks)

        # 4. Filter and Sort
        qualified = [r for r in results if r['is_qualified']]
        sorted_qualified = sorted(qualified, key=lambda x: x['score'], reverse=True)
        
        return {
            "status": "success",
            "count": len(sorted_qualified),
            "top_10": sorted_qualified[:10]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
