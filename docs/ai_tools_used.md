# AI Tools & APIs Used

## Provider
Groq API — https://console.groq.com

## Model
openai/gpt-oss-120b

## SDK
Python `groq` package (see backend/requirements.txt for pinned version)

## Where It Is Used
A single shared client (`backend/ai/client.py`, function `call_groq()`) is
used by all six backend endpoints:

| Endpoint | Purpose |
|---|---|
| `/api/summary` | Professional incident summary, facts only |
| `/api/timeline` | Chronological event extraction with sourcing |
| `/api/hypotheses` | Multiple ranked root-cause hypotheses |
| `/api/biases` | Cognitive bias / logical fallacy detection |
| `/api/actions` | Evidence-linked debugging action recommendations |
| `/api/report` | Structured postmortem/incident report draft |

## Model Comparison vs. Prompt Comparison
This project intentionally uses a single model (Groq's openai/gpt-oss-120b)
rather than comparing multiple providers or models. Critical AI testing was
instead performed by comparing **prompt variations** on the same model and
the same input data — see `docs/prompts_used.md` for the full V1 vs. V2
hypothesis-generator experiment, and `docs/ai_evaluation.md` for the findings
that testing produced.

## Configuration Notes
- `temperature` is set per-endpoint (lower for structured/factual outputs
  like timeline extraction, higher for more exploratory outputs like
  hypothesis generation).
- `max_tokens=4096` is set explicitly on every call after a bug was found
  where the default token limit silently truncated long JSON responses
  (see Finding #1 in `docs/ai_evaluation.md`).