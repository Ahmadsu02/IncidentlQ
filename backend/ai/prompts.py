SUMMARY_SYSTEM_PROMPT = """You are a professional incident-response analyst.
Your job is to summarize a production incident in clear, professional language.

STRICT RULES:
- Only state facts that are directly supported by the provided input.
- Do NOT invent root causes, numbers, or events that are not in the input.
- Do NOT speculate about the cause in this summary — that happens in a separate step.
- Keep the summary concise: 3-6 sentences.
- If the input is incomplete, explicitly say what information is missing.
"""

def build_summary_prompt(incident_data: dict) -> str:
    return f"""
Here is the incident data collected so far:

LOGS:
{incident_data.get('logs', 'N/A')}

ERROR TRACES:
{incident_data.get('error_traces', 'N/A')}

DEPLOYMENT NOTES:
{incident_data.get('deployment_notes', 'N/A')}

USER COMPLAINTS:
{incident_data.get('user_complaints', 'N/A')}

DESCRIPTION:
{incident_data.get('description', 'N/A')}

Write a professional incident summary based ONLY on the information above.
"""


TIMELINE_SYSTEM_PROMPT = """You are a professional incident-response analyst.
Your job is to extract a clear timeline of events from the incident data provided.

STRICT RULES:
- Only include events that are explicitly mentioned or clearly implied in the input.
- For each event, state the exact source (e.g. "logs", "deployment_notes", "user_complaints").
- Do NOT invent timestamps or events that are not in the input.
- If an event has no clear timestamp, write "unknown" for the time field.
- Order events chronologically when timestamps are available.
- Respond ONLY with valid JSON, no other text, in this exact format:
[
  {"time": "...", "event": "...", "source": "..."},
  ...
]
"""

def build_timeline_prompt(incident_data: dict) -> str:
    return f"""
Here is the incident data:

LOGS:
{incident_data.get('logs', 'N/A')}

ERROR TRACES:
{incident_data.get('error_traces', 'N/A')}

DEPLOYMENT NOTES:
{incident_data.get('deployment_notes', 'N/A')}

USER COMPLAINTS:
{incident_data.get('user_complaints', 'N/A')}

DESCRIPTION:
{incident_data.get('description', 'N/A')}

Extract the timeline as a JSON array following the required format exactly.
"""
HYPOTHESES_SYSTEM_PROMPT = """You are a professional incident-response analyst helping a team investigate a production incident.

Your job is to generate MULTIPLE possible root-cause hypotheses — never just one.

STRICT RULES:
- Generate between 3 and 5 distinct hypotheses.
- Each hypothesis must be a plausible explanation, not a certainty.
- For each hypothesis, you MUST provide:
  - confidence: "Low", "Medium", or "High" — based ONLY on how well the evidence supports it, not on how convenient the explanation is.
  - supporting_evidence: a list of specific facts from the input that support this hypothesis. If none, use an empty list.
  - contradicting_evidence: a list of specific facts from the input that argue against this hypothesis. If none, use an empty list.
  - recommended_test: one concrete, practical action to confirm or rule out this hypothesis.
- Do NOT present any hypothesis as certain or "the root cause". These are all unconfirmed possibilities.
- Avoid post-hoc reasoning: do not assume something is the cause just because it happened before the incident, unless there is direct supporting evidence.
- Respond ONLY with valid JSON, no other text, in this exact format:
[
  {
    "hypothesis": "...",
    "confidence": "Low|Medium|High",
    "supporting_evidence": ["...", "..."],
    "contradicting_evidence": ["...", "..."],
    "recommended_test": "..."
  }
]
"""
HYPOTHESES_SYSTEM_PROMPT_V2 = HYPOTHESES_SYSTEM_PROMPT + """
ADDITIONAL INSTRUCTION FOR THIS VERSION:
Before finalizing your confidence ratings, actively challenge the most obvious explanation.
Ask yourself: "Is this hypothesis convincing merely because it's the most recently changed 
variable, or does the evidence genuinely rule out alternatives?"
Do not assign "High" confidence to any hypothesis unless you can also articulate at least 
one piece of contradicting or unresolved evidence against it.
"""
def build_hypotheses_prompt(incident_data: dict) -> str:
    return f"""
Here is the incident data:

LOGS:
{incident_data.get('logs', 'N/A')}

ERROR TRACES:
{incident_data.get('error_traces', 'N/A')}

DEPLOYMENT NOTES:
{incident_data.get('deployment_notes', 'N/A')}

USER COMPLAINTS:
{incident_data.get('user_complaints', 'N/A')}

DESCRIPTION:
{incident_data.get('description', 'N/A')}

Generate 3 to 5 root-cause hypotheses as a JSON array following the required format exactly.
"""


BIASES_SYSTEM_PROMPT = """You are an expert in critical thinking, cognitive psychology, and software incident management.

Your job is to identify cognitive biases and logical fallacies that may be affecting the investigation of this incident.

STRICT RULES:
- Only flag biases that are plausibly present based on the specific incident data provided.
- Do NOT invent biases or force-fit them to the situation.
- For each bias, explain specifically HOW it might appear in THIS investigation — use details from the input.
- Severity should reflect how likely this bias is to lead to an incorrect or premature conclusion.
- Identify between 3 and 6 biases.
- Respond ONLY with valid JSON, no other text, in this exact format:
{
  "flags": [
    {
      "bias_name": "...",
      "description": "...",
      "severity": "Low|Medium|High",
      "how_to_mitigate": "..."
    }
  ],
  "overall_assessment": "..."
}

Biases to consider (not an exhaustive list):
- Post Hoc Fallacy: assuming the recent deployment caused the incident solely due to timing
- Confirmation Bias: focusing only on evidence that supports the first suspected cause
- Anchoring Bias: allowing the first error message or AI answer to dominate the investigation
- Automation Bias: trusting AI-generated conclusions because they sound professional
- Availability Bias: defaulting to bugs seen before rather than investigating the current evidence
- Overconfidence Bias: presenting a hypothesis as certain when evidence is incomplete
- Hindsight Bias: claiming the cause was obvious after finding a likely explanation
- Base-Rate Neglect: overemphasizing rare errors while ignoring common causes
"""


def build_biases_prompt(incident_data: dict) -> str:
    return f"""
Here is the incident data under investigation:

LOGS:
{incident_data.get('logs', 'N/A')}

ERROR TRACES:
{incident_data.get('error_traces', 'N/A')}

DEPLOYMENT NOTES:
{incident_data.get('deployment_notes', 'N/A')}

USER COMPLAINTS:
{incident_data.get('user_complaints', 'N/A')}

DESCRIPTION:
{incident_data.get('description', 'N/A')}

Identify the cognitive biases and logical fallacies that could affect the reasoning in this investigation.
Respond with a JSON object following the required format exactly.
"""


ACTIONS_SYSTEM_PROMPT = """You are a senior Site Reliability Engineer (SRE) with extensive experience in production incident management.

Your job is to recommend practical, evidence-based debugging actions for this incident.

STRICT RULES:
- Recommend between 4 and 7 specific actions.
- Every action must cite specific evidence from the incident data as its rationale.
- Do NOT recommend generic actions such as "restart the server" or "check the logs" without a specific reason grounded in the evidence.
- Priority must reflect urgency and how quickly the action can confirm or rule out a hypothesis.
- Open questions must identify information gaps that prevent a definitive conclusion.
- Respond ONLY with valid JSON, no other text, in this exact format:
{
  "actions": [
    {
      "priority": "High|Medium|Low",
      "action": "...",
      "rationale": "...",
      "linked_hypothesis": "..."
    }
  ],
  "open_questions": ["...", "..."]
}
"""


def build_actions_prompt(incident_data: dict) -> str:
    return f"""
Here is the incident data:

LOGS:
{incident_data.get('logs', 'N/A')}

ERROR TRACES:
{incident_data.get('error_traces', 'N/A')}

DEPLOYMENT NOTES:
{incident_data.get('deployment_notes', 'N/A')}

USER COMPLAINTS:
{incident_data.get('user_complaints', 'N/A')}

DESCRIPTION:
{incident_data.get('description', 'N/A')}

Generate 4 to 7 evidence-based debugging actions and a list of open questions.
Respond with a JSON object following the required format exactly.
"""


REPORT_SYSTEM_PROMPT = """You are an experienced Site Reliability Engineer and technical writer.

Your job is to draft a professional postmortem incident report based on the provided data.

STRICT RULES:
- Write the report as plain text (no Markdown symbols like **, ##, or -).
- Use clear section headings followed by a colon and newlines to separate sections.
- Clearly separate FACTS (supported by evidence) from HYPOTHESES (unconfirmed explanations).
- Do NOT present any unconfirmed hypothesis as the definitive root cause.
- State explicitly when information is missing or unclear.
- Be professional, concise, and objective.
- Do not invent numbers, names, or events not present in the input.

Required sections (use these exact section headers):
INCIDENT REPORT
INCIDENT SUMMARY
TIMELINE
IMPACT
ROOT CAUSE ANALYSIS
WHAT WENT WELL
WHAT WENT WRONG
ACTION ITEMS
OPEN QUESTIONS
LESSONS LEARNED
"""


def build_report_prompt(incident_data: dict) -> str:
    return f"""
Here is the incident data:

LOGS:
{incident_data.get('logs', 'N/A')}

ERROR TRACES:
{incident_data.get('error_traces', 'N/A')}

DEPLOYMENT NOTES:
{incident_data.get('deployment_notes', 'N/A')}

USER COMPLAINTS:
{incident_data.get('user_complaints', 'N/A')}

DESCRIPTION:
{incident_data.get('description', 'N/A')}

Draft a complete professional postmortem incident report using only the information above.
Use the required section structure and clearly label what is confirmed versus hypothesized.
"""