import json
from fastapi import APIRouter
from models.schemas import IncidentInput, HypothesesResponse
from ai.client import call_groq
from ai.prompts import HYPOTHESES_SYSTEM_PROMPT, build_hypotheses_prompt

router = APIRouter()

@router.post("/hypotheses", response_model=HypothesesResponse)
def generate_hypotheses(incident: IncidentInput):
    prompt = build_hypotheses_prompt(incident.dict())
    result = call_groq(
        prompt=prompt,
        system_prompt=HYPOTHESES_SYSTEM_PROMPT,
        temperature=0.4
    )

    cleaned = result.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        hypotheses = json.loads(cleaned)
    except json.JSONDecodeError:
        hypotheses = []

    return HypothesesResponse(hypotheses=hypotheses)