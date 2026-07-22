from ai.client import call_groq

hypothesis_to_challenge = """
Hypothesis: The PAYMENT_TIMEOUT environment variable was unintentionally set to 30 seconds, 
causing the payment client to abort requests after 30 s and report gateway timeouts.

Supporting evidence:
- Deployment notes state: "PAYMENT_TIMEOUT env variable: accidentally reverted to 30s (intended value was 60s)"
- All error logs show "Gateway timeout after 30s" and the exception mentions a read timeout of 30 s
- The incident started ~1 minute after the deployment that introduced the env change

This hypothesis was rated "High confidence" with no contradicting evidence listed.
"""

prompt = f"""
{hypothesis_to_challenge}

You are reviewing this hypothesis as a skeptical senior engineer. Argue AGAINST this hypothesis.
What evidence contradicts it? What alternative explanation could be equally or more plausible? 
Be specific and rigorous - do not just restate the supporting evidence.
"""

result = call_groq(
    prompt=prompt,
    system_prompt="You are a skeptical senior site reliability engineer whose job is to stress-test a colleague's incident hypothesis before the team commits to it. Actively look for weaknesses, gaps, or alternative explanations.",
    temperature=0.4
)

print("=== AI ARGUING AGAINST ITS OWN TOP HYPOTHESIS ===")
print(result)