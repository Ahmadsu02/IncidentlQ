import os
from dotenv import load_dotenv
from groq import Groq

# تحميل متغيرات البيئة من ملف .env
load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def call_groq(prompt: str, system_prompt: str = None, model: str = "openai/gpt-oss-120b", temperature: float = 0.3) -> str:
    """
    يرسل prompt لـ Groq API ويرجع الرد كـ نص.
    """
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=4096
    )
    return response.choices[0].message.content