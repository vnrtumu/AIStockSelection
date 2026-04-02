from typing import TypedDict, List, Dict, Optional

class AgentState(TypedDict):
    ticker: str
    market_context: str  # Real-time market data string injected into prompts
    messages: List[Dict[str, str]]  # list of {"role": "agent_name", "content": "message", "type": "info|question|answer|decision"}
    turn_count: int
    max_turns: int
    conviction_score: Optional[float]
    entry_zone: Optional[List[float]]
    target: Optional[float]
    stop_loss: Optional[float]
    action: Optional[str] # "BUY", "SELL", "HOLD"
    ready_for_execution: bool
