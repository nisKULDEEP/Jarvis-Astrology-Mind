from fastapi import FastAPI, HTTPException
from astro import get_panchang, get_chart, compute_remedies, compute_dasha
from middleware import require_auth
from astro.api.prediction import router as prediction_router
from astro.ai.daily_prediction_summary import generate_daily_summary_for_user



app = FastAPI()

# Routes

app.include_router(prediction_router)

@app.get("/health")
async def health():
    return {"status":"ok", "service":"Jarvis"}

@app.post("/v1/get_panchang")
@require_auth
async def api_get_panchang(body: dict):
    date = body.get("date")
    location = body.get("location")

    if not date or not location:
        raise HTTPException(status_code=400, detail="date + location required")

    try:
        data = get_panchang(date, location)
        return data
    except Exception as e:
        print(f"ERROR in get_panchang: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/v1/get_chart")
@require_auth
async def api_get_chart(body: dict):
    dob = body.get("dob")
    birth_time = body.get("birth_time")
    birth_place = body.get("birth_place")

    if not dob or not birth_time or not birth_place:
        raise HTTPException(status_code=400, detail="Required: dob, birth_time, birth_place")

    try:
        data = get_chart(dob, birth_time, birth_place)
        return data
    except Exception as e:
        print(f"ERROR in get_chart: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/v1/get_remedies")
@require_auth
async def api_get_remedies(body: dict):
    chart = body.get("chart")
    
    if not chart:
        raise HTTPException(status_code=400, detail="Required: chart data")
    
    try:
        data = compute_remedies(chart)
        return data
    except Exception as e:
        print(f"ERROR in get_remedies: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/v1/get_dasha")
@require_auth
async def api_get_dasha(body: dict):
    chart = body.get("chart")
    
    if not chart:
        raise HTTPException(status_code=400, detail="Required: chart data")
    
    try:
        data = compute_dasha(chart)
        return data
    except Exception as e:
        print(f"ERROR in get_dasha: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.post("/v1/match")
@require_auth
async def full_kundli_match(body: dict):
    """
    Complete kundli matching endpoint.
    Expects: {boy: {chart: {...}}, girl: {chart: {...}}}
    """
    boy = body.get("boy")
    girl = body.get("girl")

    if not boy or not girl:
        raise HTTPException(status_code=400, detail="Missing boy/girl")

    try:
        # Extract chart if nested inside {"chart": {...}}
        boy_chart = boy.get("chart", boy)
        girl_chart = girl.get("chart", girl)

        # Import the orchestrator from full_match
        from astro.matching.full_match import compute_full_matching
        
        # Use the refactored matching orchestrator
        result = compute_full_matching(boy_chart, girl_chart)
        
        return result

    except Exception as e:
        print(f"ERROR in full_kundli_match: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


# run
# uvicorn main:app --reload
