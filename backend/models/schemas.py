from pydantic import BaseModel


class IncidentInput(BaseModel):
    logs: str = ""
    error_traces: str = ""
    deployment_notes: str = ""
    user_complaints: str = ""
    description: str = ""


class SummaryResponse(BaseModel):
    summary: str


class TimelineEvent(BaseModel):
    time: str
    event: str
    source: str


class TimelineResponse(BaseModel):
    events: list[TimelineEvent]


class Hypothesis(BaseModel):
    hypothesis: str
    confidence: str  # "Low", "Medium", "High"
    supporting_evidence: list[str]
    contradicting_evidence: list[str]
    recommended_test: str


class HypothesesResponse(BaseModel):
    hypotheses: list[Hypothesis]


class BiasFlag(BaseModel):
    bias_name: str
    description: str
    severity: str  # "Low", "Medium", "High"
    how_to_mitigate: str


class BiasDetectorResponse(BaseModel):
    flags: list[BiasFlag]
    overall_assessment: str


class Action(BaseModel):
    priority: str  # "High", "Medium", "Low"
    action: str
    rationale: str
    linked_hypothesis: str


class ActionsResponse(BaseModel):
    actions: list[Action]
    open_questions: list[str]


class ReportResponse(BaseModel):
    report: str