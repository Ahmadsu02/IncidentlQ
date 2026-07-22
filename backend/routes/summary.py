from fastapi import APIRouter
from models.schemas import IncidentInput, SummaryResponse
from ai.client import call_groq
from ai.prompts import SUMMARY_SYSTEM_PROMPT, build_summary_prompt

router = APIRouter()

@router.post("/summary", response_model=SummaryResponse)
def generate_summary(incident: IncidentInput):
    prompt = build_summary_prompt(incident.dict())
    result = call_groq(
        prompt=prompt,
        system_prompt=SUMMARY_SYSTEM_PROMPT,
        temperature=0.2
    )
    return SummaryResponse(summary=result)