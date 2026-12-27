import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"

def ask_ai(question):

    print("\nConnecting to Local AI...")

    payload = {
        "model": "llama3.2:3b",
        "prompt": question,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result["response"]

    except Exception as e:
        return "Connection Error: " + str(e)


print("=" * 50)
print("   AGENTIC AI - CYBER INTELLIGENCE")
print("=" * 50)

while True:

    question = input("\nEnter your question (type exit to stop): ")

    if question.lower() == "exit":
        print("AI session closed.")
        break

    answer = ask_ai(question)

    print("\nAI RESPONSE:")
    print(answer)
