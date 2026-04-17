from fastapi import APIRouter, HTTPException
from services.intelligence_funnel import IntelligenceFunnel

router = APIRouter(prefix="/api/intelligence", tags=["intelligence"])
funnel = IntelligenceFunnel()

@router.post("/sweep")
async def run_intelligence_sweep():
    """Triggers the 360-degreeEquities scan."""
    try:
        results = await funnel.run_360_scan(is_etf=False)
        return {"status": "success", "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/etf-sweep")
async def run_etf_sweep():
    """Triggers the ETF sector rotation scan."""
    try:
        results = await funnel.run_360_scan(is_etf=True)
        return {"status": "success", "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
