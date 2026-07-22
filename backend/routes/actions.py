import json
from fastapi import APIRouter
from models.schemas import IncidentInput, ActionsResponse
from ai.client import call_groq
from ai.prompts import ACTIONS_SYSTEM_PROMPT, build_actions_prompt

router = APIRouter()


@router.post("/actions", response_model=ActionsResponse)
def suggest_actions(incident: IncidentInput):
    prompt = build_actions_prompt(incident.model_dump())
    result = call_groq(
        prompt=prompt,
        system_prompt=ACTIONS_SYSTEM_PROMPT,
        temperature=0.3
    )

    cleaned = result.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

    try:
        data = json.loads(cleaned)
        actions = data.get("actions", [])
        open_questions = data.get("open_questions", [])
    except json.JSONDecodeError:
        actions = []
        open_questions = []

    return ActionsResponse(actions=actions, open_questions=open_questions)