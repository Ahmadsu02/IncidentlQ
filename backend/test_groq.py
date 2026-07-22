from ai.client import call_groq

if __name__ == "__main__":
    result = call_groq(
        prompt="Say hello and confirm you are working correctly in one short sentence.",
        system_prompt="You are a helpful assistant."
    )
    print("=== Groq Response ===")
    print(result)