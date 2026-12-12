
import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

api_key = os.getenv("GROQ_API_KEY", "").strip()

if not api_key:
    raise RuntimeError("GROQ_API_KEY is missing.")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": "Write a short marketing tagline for a skincare brand."
            }
        ],
        temperature=0.7,
        max_tokens=150,
    )

    print("\nGROQ API CONNECTION SUCCESSFUL")
    print("\nGenerated Content:")
    print(response.choices[0].message.content)
    print("\nModel:", response.model)

except Exception as error:
    print("\nGROQ API REQUEST FAILED")
    print("Error:", str(error))

