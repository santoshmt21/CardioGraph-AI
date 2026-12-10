
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

response = client.chat.completions.create(
    model=os.getenv("LLM_MODEL", "openai/gpt-oss-20b"),
    messages=[
        {
            "role": "system",
            "content": "You are a medical education assistant."
        },
        {
            "role": "user",
            "content": "Explain the relationship between type 2 diabetes and chronic kidney disease in two sentences."
        }
    ],
    temperature=0.2,
    max_completion_tokens=512
)

print("\nGroq API connected successfully!\n")
print(response.choices[0].message.content)
