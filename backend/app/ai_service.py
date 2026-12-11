
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "llama3.2:3b"


def generate_ai_response(prompt):

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result.get("response", "").strip()

    except requests.exceptions.RequestException as error:

        print("Ollama connection error:", error)

        raise Exception("Could not connect to Ollama AI")


def summarize_email(subject, body):

    prompt = f"""
You are MailMind, an intelligent email assistant.

Summarize the following email in 2-3 short sentences.

Use simple and clear English.
Mention important dates, deadlines and required actions.

Subject: {subject}

Email Content:
{body}

Summary:
"""

    return generate_ai_response(prompt)
