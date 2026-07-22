# Ethical and Professional Questions — IncidentIQ

These answers are grounded in the concrete findings documented in
`ai_evaluation.md`, not in generic AI-ethics statements — each answer
references the specific test result that motivates it.

---

## 1. What could go wrong if engineers trust the AI too much?

Finding #6 (`ai_evaluation.md`) showed the model fabricating a specific
non-existent code variable (`PAYMENT_CLIENT_READ_TIMEOUT`), a fictitious
"grep of the repository," and traffic-graph evidence that was never
provided — while directly contradicting a fact that *was* provided (the
Stripe status page showing no incidents). An engineer who trusted this
output without verification could:
- Chase a root cause that does not exist, wasting investigation time during
  an active, revenue-impacting incident.
- Discard a true fact (no external Stripe outage) because the AI's more
  confident, more detailed-sounding rebuttal implied otherwise.
- Make a remediation decision (e.g., a config rollback) based on "evidence"
  that was invented, not observed.

## 2. Should the tool ever claim that it found the root cause, or should it only present likely hypotheses?

It should only ever present likely hypotheses. Finding #5 showed that even
when the report prompt explicitly forbade presenting an unconfirmed
hypothesis as definitive, the model still produced a section titled
**"ROOT CAUSE (provisional)"** written in declarative language. The lesson is
that hedging words inside a paragraph are not enough — the section itself
must never be labeled "Root Cause." It should always be labeled something
like "Leading Hypothesis (Unconfirmed)" so that a reader skimming section
headers under time pressure cannot mistake it for a confirmed finding.

## 3. How should uncertainty be shown to users?

Uncertainty needs to be structural, not just textual:
- Confidence level (Low/Medium/High) should be a prominent, separate field —
  not buried in prose — as already enforced by the `Hypothesis` schema.
- Every "High confidence" hypothesis should be required to list at least one
  piece of contradicting evidence. The prompt-variation experiment
  (`prompts_used.md`) showed that simply *requiring* this measurably reduced
  overconfident ratings and surfaced evidence the original prompt omitted.
- No output should ever use a section header implying certainty (see
  Question 2).

## 4. What information should not be sent to external AI APIs?

For this specific project's domain (production incident data), the
following should never be sent to Groq or any external LLM API without
redaction:
- Personally identifiable information — for example, the sample data already
  contains a social-media handle (`@customer_8821`) and a named engineer
  (`jsmith`); in a real incident this would need anonymization first.
- Real credentials, tokens, or API keys, even if they appear accidentally in
  raw logs or stack traces.
- Detailed descriptions of unpatched security vulnerabilities.
- Precise financial or personal customer data beyond what is needed to
  describe the technical failure.

## 5. How can private logs, user data, or security-sensitive data be protected?

- Apply automatic masking/redaction of common PII patterns (emails, phone
  numbers, usernames, tokens) before any data reaches `call_groq()`.
- Do not persist incident payloads in any database without encryption at
  rest; this project currently has no persistence layer, but this becomes
  critical the moment one is added.
- Review the AI provider's data-retention and training-use policy before any
  real production use — a student/prototype context is not equivalent to a
  production compliance context.

## 6. Who is responsible if the AI recommends a harmful action?

The human engineer or team who approves and executes the action remains
responsible — by design, IncidentIQ never executes anything automatically.
Every endpoint (`/api/actions`, `/api/hypotheses`) produces *recommended*
tests and actions for a human to review, not commands the system runs
itself. For example, if the AI suggested disabling SSL certificate pinning
in production (a real hypothesis it generated during testing) and an
engineer implemented that without considering the security trade-off, the
responsibility for that decision lies with the engineer who chose to act on
an unverified AI suggestion, not with the tool that only suggested it.

## 7. How can the tool support human judgment instead of replacing it?

- The strict Facts / Assumptions / Hypotheses / Actions separation, enforced
  throughout every schema in this project, prevents an unconfirmed AI claim
  from being displayed with the same visual/textual weight as a verified
  fact.
- Every hypothesis is required to include a `recommended_test` — the system
  is structurally designed to always push the engineer toward verification,
  never toward acceptance.
- The Bias & Fallacy Detector exists to prompt the human team to examine
  their *own* reasoning, not just the AI's — though Finding #3 shows this
  detector can itself exhibit the very bias it warns about, which is itself
  an argument for keeping a human in the loop rather than trusting the
  detector's self-assessment.
- The tool never takes irreversible action (deployments, rollbacks, config
  changes) — it only ever produces text for a human to read, question, and
  act on deliberately.
