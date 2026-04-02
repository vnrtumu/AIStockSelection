import json
import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from agents.simulator import simulate_cross_questioning_debate
from agents.agent_6_executor import revalidate_trade, execute_trade

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/debate/{ticker}")
def get_debate_transcript(ticker: str):
    """
    Triggers the LangGraph multi-agent cross-questioning debate for a ticker.
    Returns the full state including the debate transcript and final verdict.
    """
    state_result = simulate_cross_questioning_debate(ticker)
    return state_result


@router.get("/debate-stream/{ticker}")
async def stream_debate(ticker: str):
    """
    SSE endpoint. Streams each agent message as a Server-Sent Event
    so the frontend can render them one-by-one with live animations.
    """

    async def event_generator():
        # Run the blocking LangGraph call in a thread
        loop = asyncio.get_event_loop()
        final_state = await loop.run_in_executor(
            None, simulate_cross_questioning_debate, ticker
        )

        messages = final_state.get("messages", [])

        # Emit each message with a small delay for visual effect
        for i, msg in enumerate(messages):
            event_data = json.dumps({
                "type": "agent_message",
                "index": i,
                "total": len(messages),
                "message": msg,
            })
            yield f"data: {event_data}\n\n"
            await asyncio.sleep(0.6)  # stagger for animation

        # Emit the final verdict
        verdict_data = json.dumps({
            "type": "verdict",
            "action": final_state.get("action", "HOLD"),
            "conviction_score": final_state.get("conviction_score", 5.0),
            "entry_zone": final_state.get("entry_zone", [0, 0]),
            "target": final_state.get("target", 0),
            "stop_loss": final_state.get("stop_loss", 0),
            "ticker": ticker,
            "ready_for_execution": final_state.get("ready_for_execution", False),
        })
        yield f"data: {verdict_data}\n\n"

        # Signal done
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/execute/{ticker}")
def execute_trade_endpoint(ticker: str):
    """
    Agent 6 endpoint. Triggered by human approval gate.
    1. Runs pre-trade revalidation via LLM
    2. If passed, executes mock CNC order
    """
    # First get the debate state to pass to revalidation
    state = simulate_cross_questioning_debate(ticker)

    # Pre-trade revalidation
    reval = revalidate_trade(
        ticker=ticker,
        debate_messages=state.get("messages", []),
        action=state.get("action", "HOLD"),
    )

    if not reval["revalidation_passed"]:
        return {
            "status": "BLOCKED",
            "reason": reval["revalidation_response"],
            "ticker": ticker,
        }

    # Execute trade
    trade_log = execute_trade(
        ticker=ticker,
        action=state.get("action", "HOLD"),
        entry=state.get("entry_zone", [0, 0]),
        target=state.get("target", 0),
        stop_loss=state.get("stop_loss", 0),
    )

    return {
        "status": "EXECUTED",
        "revalidation": reval["revalidation_response"],
        "trade": trade_log,
    }
