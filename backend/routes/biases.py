import json
from fastapi import APIRouter
from models.schemas import IncidentInput, BiasDetectorResponse
from ai.client import call_groq
from ai.prompts import BIASES_SYSTEM_PROMPT, build_biases_prompt

router = APIRouter()


@router.post("/biases", response_model=BiasDetectorResponse)
def detect_biases(incident: IncidentInput):
    prompt = build_biases_prompt(incident.model_dump())
    result = call_groq(
        prompt=prompt,
        system_prompt=BIASES_SYSTEM_PROMPT,
        temperature=0.3
    )

    cleaned = result.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        data = json.loads(cleaned)
        flags = data.get("flags", [])
        overall = data.get("overall_assessment", "")
    except json.JSONDecodeError:
        flags = []
        overall = "Unable to parse bias analysis."

    return BiasDetectorResponse(flags=flags, overall_assessment=overall)