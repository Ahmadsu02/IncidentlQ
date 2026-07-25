import os
import time
from dotenv import load_dotenv
from groq import Groq, RateLimitError

load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def call_groq(prompt: str, system_prompt: str = None, model: str = "openai/gpt-oss-120b", temperature: float = 0.3, max_retries: int = 3) -> str:
    """
    يرسل prompt لـ Groq API ويرجع الرد كـ نص.
    لو صار Rate Limit (429)، بينتظر وبيعيد المحاولة تلقائيًا.
    """
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=4096
            )
            return response.choices[0].message.content
        except RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = 15  # ثانية، وقت آمن كافي حتى يتجدد الـ TPM limit
                print(f"[RATE LIMIT] Waiting {wait_time}s before retry (attempt {attempt + 1}/{max_retries})...")
                time.sleep(wait_time)
            else:
                raise