import os, json
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from openai import OpenAI

app = FastAPI(title="FitTrack AI API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "*").split(","), allow_credentials=False, allow_methods=["*"], allow_headers=["*"])
class MealRequest(BaseModel):
    description: str = Field(min_length=2, max_length=4000)
    language: Optional[str] = "auto"

@app.get("/health")
def health():
    return {"status": "ok", "service": "fittrack-ai-api"}

@app.post("/api/analyze-meal")
def analyze_meal(req: MealRequest):
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        raise HTTPException(status_code=503, detail="Server is missing OPENAI_API_KEY")
    client = OpenAI(api_key=key)
    prompt = "Analyze this meal for a nutrition diary. Understand Egyptian Arabic food names and colloquial quantities. Estimate calories and macros using realistic portions. If quantity is unclear, state your assumption in notes. Do not invent certainty. Return only JSON with keys: meal_name (string), items (array of objects with name and quantity strings), calories (number), protein (number grams), carbs (number grams), fat (number grams), notes (string). The sum of item estimates should be consistent with totals. Values should be non-negative. User meal: " + req.description
    try:
        result = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role":"system","content":"You are a careful nutrition estimation assistant. You are not a medical professional. Distinguish estimates from measured values."},{"role":"user","content":prompt}],
            response_format={"type":"json_object"}, temperature=0.2
        )
        data = json.loads(result.choices[0].message.content or "{}")
        for field in ("calories", "protein", "carbs", "fat"):
            data[field] = max(0, float(data.get(field, 0)))
        data.setdefault("meal_name", req.description[:80]); data.setdefault("items", []); data.setdefault("notes", "Nutrition values are estimates.")
        return data
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Meal analysis failed: {str(exc)[:240]}")
