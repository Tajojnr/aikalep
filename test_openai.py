import os
from openai import OpenAI

print("=" * 70)
print("OPENAI CONNECTION TEST")
print("=" * 70)

api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("ERROR: OPENAI_API_KEY is NOT detected.")
    print()
    print("Set the API key in this same terminal before running the test.")
    exit()

print("API KEY: DETECTED")
print("Testing model: gpt-5.6-luna")
print()

try:

    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model="gpt-5.6-luna",
        input="Say hello in one short sentence."
    )

    print("SUCCESS!")
    print()
    print("AI RESPONSE:")
    print(response.output_text)
    print()

except Exception as e:

    print("OPENAI ERROR")
    print("-" * 70)
    print(type(e).__name__)
    print(str(e))
    print("-" * 70)