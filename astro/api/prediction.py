# astro/api/prediction.py
from fastapi import APIRouter, HTTPException, Query, Body
from typing import Optional, Dict, Any
from pydantic import BaseModel
import traceback

router = APIRouter()

# Import orchestrator
from astro.ai.daily_prediction_summary import generate_daily_summary_for_user
from astro.rag.retriever import query_toon
from functools import lru_cache
from datetime import date

@lru_cache(maxsize=1000)
def _cached_prediction(dob: str, birth_time: str, birth_place: str, today_str: str, prefer_fast: bool):
    """Cached wrapper for daily prediction. today_str ensures cache invalidation daily."""
    return generate_daily_summary_for_user(
        dob=dob,
        birth_time=birth_time,
        birth_place=birth_place,
        prefer_fast=prefer_fast
    )

class KundaliInput(BaseModel):
    # either provide full kundali or the raw birth fields
    kundali: Optional[Dict[str, Any]] = None
    dob: Optional[str] = None
    birth_time: Optional[str] = None
    birth_place: Optional[Any] = None
    prefer_fast: Optional[bool] = False

@router.post("/v1/rag/query")
async def rag_query(q: str = Query(..., min_length=3), k: int = Query(5, ge=1, le=20)):
    """Quick RAG query endpoint (internal/testing)."""
    try:
        toon = query_toon(q, top_k=k)
        return {"status": "success", "query": q, "toon": toon}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/v1/prediction/today")
async def prediction_today(payload: KundaliInput = Body(...)):
    """
    Generate today's prediction.
    Provide either:
      - kundali (full chart json)
    OR
      - dob (YYYY-MM-DD), birth_time (HH:MM), birth_place (string or dict)
    """
    try:
        data = payload.dict()
        kundali = data.get("kundali")
        dob = data.get("dob")
        birth_time = data.get("birth_time")
        birth_place = data.get("birth_place")
        prefer_fast = data.get("prefer_fast", False)

        # Run orchestrator
        # Run orchestrator with caching
        # We pass today's date string to ensure cache is valid only for today
        today_str = date.today().isoformat()
        
        # Note: birth_place might be a dict, which is not hashable.
        # If it's a dict, we convert to string or handle it.
        # The input model says Optional[Any].
        # If it is a dict, lru_cache will fail.
        # We should serialize it if needed.
        place_key = str(birth_place) if isinstance(birth_place, (dict, list)) else birth_place

        result = _cached_prediction(
            dob=dob,
            birth_time=birth_time,
            birth_place=place_key,
            today_str=today_str,
            prefer_fast=prefer_fast
        )

        if result.get("status") == "error":
            raise Exception(result.get("error"))
        return result

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
