from typing import Dict, Any
from .state import AgentState
from .agent_5_orchestrator import build_trading_graph
from .market_data import fetch_market_snapshot, format_market_context

def simulate_cross_questioning_debate(ticker: str) -> AgentState:
    """
    Triggers the LangGraph multi-agent architecture setup in Orchestrator.
    Fetches real-time market data first, then executes the debate with actual prices.
    """
    # Step 1: Fetch real-time market data
    print(f"[Simulator] Fetching real-time market data for {ticker}...")
    snapshot = fetch_market_snapshot(ticker)
    market_context = format_market_context(snapshot)
    print(f"[Simulator] Market data fetched. Current price: ₹{snapshot.get('current_price', 'N/A')}")

    # Step 2: Compile the LangGraph
    trading_graph = build_trading_graph()
    
    # Step 3: Initialize the global state with real market data
    initial_state: AgentState = {
        "ticker": ticker,
        "market_context": market_context,
        "messages": [],
        "turn_count": 0,
        "max_turns": 2,
        "conviction_score": None,
        "entry_zone": None,
        "target": None,
        "stop_loss": None,
        "action": None,
        "ready_for_execution": False 
    }
    
    # Step 4: Execute the graph
    final_state = trading_graph.invoke(initial_state)
    return final_state

def stream_cross_questioning_debate(ticker: str):
    """
    Generator version of the debate simulator.
    Yields snapshots as individual agent nodes complete their processing.
    """
    # Step 1: Fetch market data
    snapshot = fetch_market_snapshot(ticker)
    market_context = format_market_context(snapshot)
    
    # Step 2: Compile graph
    trading_graph = build_trading_graph()
    
    # Step 3: Initial State
    initial_state: AgentState = {
        "ticker": ticker,
        "market_context": market_context,
        "messages": [],
        "turn_count": 0,
        "max_turns": 2,
        "conviction_score": None,
        "entry_zone": None,
        "target": None,
        "stop_loss": None,
        "action": None,
        "ready_for_execution": False 
    }
    
    # Step 4: Stream the graph
    # We yield the latest state whenever a node finishes
    for output in trading_graph.stream(initial_state):
        # LangGraph stream output is dict: {node_name: {updated_state_keys}}
        yield output

