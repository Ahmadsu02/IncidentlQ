from fastapi import APIRouter
from models.schemas import IncidentInput, ReportResponse
from ai.client import call_groq
from ai.prompts import REPORT_SYSTEM_PROMPT, build_report_prompt

router = APIRouter()


@router.post("/report", response_model=ReportResponse)
def generate_report(incident: IncidentInput):
    prompt = build_report_prompt(incident.model_dump())
    result = call_groq(
        prompt=prompt,
        system_prompt=REPORT_SYSTEM_PROMPT,
        temperature=0.2
    )
    return ReportResponse(report=result.strip())