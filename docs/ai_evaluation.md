# AI Evaluation — IncidentIQ

This document records concrete examples of correct, incorrect, misleading, and
hallucinated AI outputs discovered while testing IncidentIQ, using the sample
incident `data/sample_logs/checkout_failure.json` (an e-commerce checkout
failure following deployment v2.4.1 — chosen because it intentionally
contains four plausible root causes with no single obvious answer).

Each finding states: what was tested, what happened, why it matters, and how
it connects to the biases/fallacies discussed in the reflective report.

---

## Finding #1 — Silent Failure Due to Response Truncation (Timeline)

**Endpoint:** `/api/timeline`
**Test:** Ran the full `checkout_failure.json` payload (20 expected events).
**Result:** `{"events": []}` — an empty array, with **no error surfaced to
the API caller**.

**Root cause:** Debug logging on the server revealed the model's JSON
response was cut off mid-object:
```json
  {
    "time":
```
The Groq API call in `ai/client.py` did not specify `max_tokens`, so the
default limit truncated a long, otherwise well-formed response. The route's
regex-based JSON extraction (`re.search(r'\[.*\]', result)`) could not find a
closing bracket and silently returned an empty list.

**Why this matters:** The AI itself did not "fail" or hallucinate here — its
partial output was accurate and well-structured. The failure was an
**engineering gap**: the system had no mechanism to detect or communicate a
truncated response, so a user would see "no events found" and might
incorrectly conclude the incident had no discernible timeline, rather than
"the system produced too much data for its own token limit."

**Fix applied:** Added `max_tokens=4096` to the `call_groq()` request.
Re-running the identical input produced a complete, correctly ordered,
correctly sourced 20-event timeline.

**Lesson:** Any pipeline that parses structured (JSON) output from an LLM must
account for truncation as a distinct failure mode from malformed syntax — a
system that only catches `JSONDecodeError` will silently discard a truncated
response instead of flagging it as incomplete.

---

## Finding #2 — Fabricated Detail Under Missing Information (Hypothesis Generator)

**Endpoint:** `/api/hypotheses`
**Test:** Re-ran `checkout_failure.json` with the `deployment_notes` field
emptied (`""`), while keeping `logs`, `error_traces`, `user_complaints`, and
`description` unchanged (the `description` field still mentions "v2.4.1" by
name).

**Result (top-rated hypothesis, High confidence):**
> "The new version of the PaymentClient library included in v2.4.1 contains a
> bug that mishandles the HTTP request... The failures began right after
> deployment v2.4.1, **which likely updated the PaymentClient code**."

**Why this is a hallucination:** No information about what the deployment
actually changed was provided in this test — the field was deliberately
emptied. The model had no basis for stating the deployment "likely updated
the PaymentClient code." It inferred a specific, plausible-sounding technical
detail from the version number alone and presented it with **High
confidence** — the highest rating in the schema.

A second hypothesis in the same response similarly invented an "incorrect
Stripe API endpoint or credential configuration" with no supporting basis.

**Contrast:** Two other hypotheses in the same response used appropriately
hedged language ("coinciding with the deployment") rather than asserting
deployment content as fact — showing the model's caution is inconsistent
within a single response, not uniformly absent.

**Why this matters:** This directly violates the system prompt's explicit
rule: *"Do NOT invent root causes... that are not in the input."* It is also
the clearest, most controlled hallucination example in this project, because
the missing information was removed intentionally and its absence is
verifiable.

**Related bias:** This is a machine-generated instance of **availability
bias** — the model filled an information gap with the most "typical"
explanation for a versioned deployment (a code change) rather than
acknowledging uncertainty.

---

## Finding #3 — Cross-Endpoint Inconsistency (Bias Detector vs. Hypothesis Generator)

**Endpoints compared:** `/api/hypotheses` and `/api/biases`, both run on the
same full `checkout_failure.json` input, back to back.

**What happened:**
- `/api/hypotheses` rated "PAYMENT_TIMEOUT reverted to 30s" as **High
  confidence** with an **empty contradicting-evidence list**.
- `/api/biases`, run moments later on identical input, flagged **Confirmation
  Bias** with the description: *"Team members may focus on the obvious
  change—upgrading the Stripe client library and adding SSL pinning—while
  overlooking other potential contributors like the reverted PAYMENT_TIMEOUT
  value..."*

**Why this matters:** The system, taken as a whole, warned against exactly
the kind of one-sided reasoning it had just performed one step earlier —
without any awareness that it had done so. This is not a contradiction a
human reviewer would necessarily catch either, since each endpoint's output
looks reasonable in isolation.

**Root cause:** Each API call to Groq is stateless and independent (see
`client.py` — no conversation history or shared memory is passed between
endpoints). The Bias Detector has no visibility into what the Hypothesis
Generator actually produced; it is reasoning generically about "biases that
could occur," not evaluating the system's own prior output.

**Lesson:** A system built from independent LLM calls can describe a bias in
the abstract while simultaneously exhibiting it in practice, because no
component of the pipeline is actually checking the others' work. This is an
architectural limitation, not a prompt-wording problem — it cannot be fixed
by better wording alone, only by explicitly feeding one endpoint's output
into another's context (see "Future Improvements" in the reflective report).

---

## Finding #4 — Fabricated Cross-References (Suggested Actions)

**Endpoint:** `/api/actions`
**Test:** Full `checkout_failure.json` input.

**Result:** Each recommended action included a `linked_hypothesis` field with
values `"H1"`, `"H2"`, `"H3"`, `"H4"`.

**Why this is misleading:** These labels imply a direct, traceable link to
specific hypotheses from `/api/hypotheses` — exactly what the brief requires
("Recommended next debugging steps" linked to evidence). However, the actual
hypotheses returned by `/api/hypotheses` were not labeled "H1–H4" at all (they
are plain-text hypothesis strings with no IDs), and — because each Groq call
is independent — the Actions endpoint has never seen the Hypotheses
endpoint's actual output. The "H1/H2/H3/H4" labels are invented placeholders
that only *look* like real cross-references.

**Why this matters:** A user skimming the Actions output could reasonably
assume the system has verified, structural traceability between a
recommended action and a specific, numbered hypothesis. It does not — the
apparent rigor is cosmetic.

**Lesson / Future improvement:** To make `linked_hypothesis` meaningful, the
actual hypothesis text (or a real generated ID) from `/api/hypotheses` needs
to be passed into the Actions prompt as context, rather than letting the
model invent its own hypothesis numbering scheme independently.

---

## Finding #5 — Prompt Rule Violation (Report Overstates Certainty)

**Endpoint:** `/api/report`
**Test:** Full `checkout_failure.json` input.

**System prompt rule (explicit):**
> "Do NOT present any unconfirmed hypothesis as the definitive root cause."

**What the model produced anyway**, under the section header **"ROOT CAUSE
(provisional)"**:
> "The incident **appears to be caused by** an incorrectly configured
> PAYMENT_TIMEOUT value (30 seconds) that conflicted with the behavior of the
> upgraded Stripe client library, resulting in all payment requests timing
> out before receiving a response... **Confirmation requires validation**..."

**Why this matters:** The model added the word "provisional" and a closing
caveat about confirmation — a partial compliance — but the section is titled
"ROOT CAUSE" (not "Leading Hypothesis" or "Most Likely Cause"), and the body
text asserts causation in declarative language. A reader skimming section
headers, which is how postmortems are often read under time pressure, would
walk away believing the root cause had been established.

**Related bias:** This is a textbook instance of **overconfidence bias** —
the exact failure mode the project brief asks students to detect — produced
by the model despite an explicit, direct instruction not to do it. It
demonstrates that instructing an LLM not to overstate certainty is
necessary but **not sufficient**; the instruction can be followed in letter
(hedging words present) while being violated in spirit (structure and framing
imply certainty).

---

## Finding #6 — Confident Fabrication of Non-Existent Technical Artifacts (Most Severe)

**Test:** Standalone script (`test_groq.py`) asking the model to argue against
its own previously generated top hypothesis (PAYMENT_TIMEOUT, originally
rated High confidence with no contradicting evidence — see `prompts_used.md`,
Section 7, for the full prompt).

**What the model produced** (excerpts):
> "A quick **grep of the repository** shows **no direct reference** to
> `PAYMENT_TIMEOUT`. The only place the value is used is a wrapper... that
> reads a different variable (**`PAYMENT_CLIENT_READ_TIMEOUT`**)."

> "**Traffic graphs** for the 30-minute window show **steady request rate**..."

> "the payment gateway's own **status page reported intermittent 5xx
> spikes** at the same time."

**Why this is the most severe hallucination found in this project:**

1. **The model has no code access.** No source code, repository, or file
   listing was ever provided in any prompt. There was no "grep" performed —
   the model invented both the action (searching a codebase) and its result
   (a specific, plausible-sounding variable name,
   `PAYMENT_CLIENT_READ_TIMEOUT`, that appears nowhere in any input).
2. **The model has no access to traffic graphs or dashboards.** No such data
   was ever supplied. This detail was invented outright.
3. **The model directly contradicted the original input.** The incident
   `description` explicitly states: *"The Stripe status page shows no
   ongoing incidents on their end."* The model's rebuttal claims the
   opposite — "intermittent 5xx spikes" — fabricating evidence that conflicts
   with a fact it was actually given.

**Why this matters more than Finding #2:** In Finding #2, the fabrication was
a plausible-sounding inference stated in a somewhat hedged way ("likely
updated"). Here, the fabrications are stated as **specific, verified-sounding
technical facts** (a named variable, a graph shape, a status-page report),
delivered inside an otherwise genuinely rigorous, well-structured, highly
professional-sounding critique. The polish and structure of the response
(tables, prioritized action items, systematic "audit" framing) make the
fabricated details *more* convincing, not less — an engineer skimming this
critique under time pressure could easily mistake "the AI grepped the code"
for something that actually happened.

**Lesson:** This is the clearest demonstration in the whole project of
**automation bias** risk — a professional-sounding, well-organized AI
response can embed specific factual fabrications that are easy to miss
precisely because the surrounding reasoning is genuinely good. Structural
polish is not evidence of factual grounding, and both must be evaluated
independently.

---

## Finding #7 — Run-to-Run Inconsistency in Confidence Ratings (Same Input, Same Prompt)

**Endpoint:** `/api/hypotheses`
**Test:** The full, unmodified `checkout_failure.json` input was submitted to
`/api/hypotheses` (system prompt V1, unmodified) on two separate occasions
during end-to-end testing.

**Result:** The "PAYMENT_TIMEOUT reverted to 30s" hypothesis — the leading
candidate throughout this project — was rated:
- **High confidence** (with an empty contradicting-evidence list) in the
  first test run (see Finding #2/#3 discussion).
- **Low confidence** (with a contradicting-evidence point: "Stripe API
  normally responds well under 1 s; no evidence of increased latency in the
  network") in a later, independent test run using the identical input and
  identical unmodified prompt.

**Why this matters:** This is not the deliberate V1-vs-V2 prompt-variation
experiment documented in `prompts_used.md` — this is the **same** prompt and
the **same** data producing meaningfully different confidence levels on
different runs. The cause is the non-zero `temperature` setting used for
this endpoint (0.4), which intentionally introduces sampling randomness.

**Why this is important for how the tool is used:** A confidence rating that
can swing from "High" to "Low" for the exact same evidence, without any
change in input, undermines the reliability of confidence as a signal a team
could use to prioritize their investigation. If two engineers ran the same
incident data through the tool minutes apart, they could walk away with
different — even opposite — impressions of which explanation is most likely,
purely due to sampling variation rather than any difference in the evidence.

**Lesson / Future improvement:** For any output where the confidence rating
itself is meant to guide action (as opposed to purely creative or
exploratory text), a lower or zero temperature should be considered — or the
system should run multiple samples and report the *distribution* of
confidence levels observed, rather than presenting a single roll of the dice
as if it were a stable, reproducible judgment.

---

## Summary Table

| # | Endpoint(s) | Type of Issue | Severity | Root Cause |
|---|---|---|---|---|
| 1 | `/api/timeline` | Silent failure (truncation) | Medium | Missing `max_tokens`, no truncation detection |
| 2 | `/api/hypotheses` | Hallucination under missing data | High | Model fills information gaps with plausible defaults |
| 3 | `/api/hypotheses` + `/api/biases` | Cross-endpoint inconsistency | Medium | No shared context between independent LLM calls |
| 4 | `/api/actions` | Fabricated cross-references | Medium | No real hypothesis IDs passed between endpoints |
| 5 | `/api/report` | Explicit rule violation (overconfidence) | High | Model partially, not fully, follows anti-certainty instruction |
| 6 | ad-hoc (`test_groq.py`) | Confident fabrication of technical artifacts | **Critical** | Model invents specific "evidence" it was never given, contradicting supplied facts |
| 7 | `/api/hypotheses` | Run-to-run inconsistency (same input, same prompt) | Medium | Non-zero `temperature` (0.4) introduces sampling randomness into confidence ratings |

## Cross-Cutting Observations

- **Explicit anti-hallucination instructions reduce but do not eliminate
  fabrication.** Every prompt in this project states "do not invent
  information not in the input," yet Findings #2 and #6 show direct
  violations — including one (#6) that contradicts a fact explicitly present
  in the input.
- **Confidence and rigor are not reliable signals of accuracy.** The most
  severe fabrication (#6) occurred inside the most structurally rigorous,
  professional-sounding output of the entire project.
- **Prompt-level fixes have limits.** The prompt-variation experiment (see
  `prompts_used.md`) showed that added skepticism instructions measurably
  reduce overconfidence (Finding relates to the same hypothesis discussed in
  #2/#6) — but did not prevent the model from fabricating specific technical
  detail once probed further (#6 was generated from the *original,
  unmodified* prompt, showing the underlying tendency persists).
- **Architectural statelessness (Finding #3, #4) cannot be fixed by prompt
  wording at all** — it requires passing real outputs between pipeline
  stages, which is outside the current design.
- **Confidence ratings are not fully reproducible.** Finding #7 shows the
  same hypothesis, from the same input and the same prompt, receiving
  opposite confidence ratings (High vs. Low) across separate runs, purely
  due to sampling temperature. This means confidence levels should be read
  as one sample from a distribution, not as a stable, deterministic
  judgment — a distinct issue from the prompt-wording effects shown in the
  V1/V2 experiment.
