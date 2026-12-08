import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "API key not found. Check your .env file."
    )

# Connect to Groq
client = Groq(api_key=api_key)

try:
    print("Connecting to Groq...")

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": (
                    "Create a simple 3-day Python learning "
                    "plan for a beginner. Use numbered days."
                ),
            }
        ],
    )

    print("\nSUCCESS! Groq API is working.")
    print("\nGenerated learning plan:\n")
    print(response.choices[0].message.content)

except Exception as e:
    print("\nGroq API request failed.")
    print("Error:", e)