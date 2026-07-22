import json
import re
from fastapi import APIRouter
from models.schemas import IncidentInput, TimelineResponse
from ai.client import call_groq
from ai.prompts import TIMELINE_SYSTEM_PROMPT, build_timeline_prompt

router = APIRouter()

@router.post("/timeline", response_model=TimelineResponse)
def generate_timeline(incident: IncidentInput):
    prompt = build_timeline_prompt(incident.dict())
    result = call_groq(
        prompt=prompt,
        system_prompt=TIMELINE_SYSTEM_PROMPT,
        temperature=0.1
    )

    # Find the JSON array even if surrounded by prose or code fences
    match = re.search(r'\[.*\]', result, re.DOTALL)
    if not match:
        print("[TIMELINE DEBUG] No JSON array found in AI response:")
        print(result)
        return TimelineResponse(events=[])

    try:
        events = json.loads(match.group())
    except json.JSONDecodeError as e:
        print(f"[TIMELINE DEBUG] JSON parse error: {e}")
        print("[TIMELINE DEBUG] Raw AI response:")
        print(result)
        events = []

    return TimelineResponse(events=events)