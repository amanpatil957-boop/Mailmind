
import requests
import re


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


# =====================================
# 1. EMAIL SUMMARIZATION
# =====================================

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


# =====================================
# 2. EMAIL CLASSIFICATION
# =====================================

def classify_email(subject, body):

    prompt = f"""
You are MailMind, an intelligent email classification assistant.

Classify the email into exactly ONE category.

IMPORTANT:
- Job and internship opportunities
- Interview schedules
- College assignments and exams
- Deadlines and urgent requests
- Important bills and payment reminders
- Messages requiring action or a response

NORMAL:
- Newsletters
- Promotional emails and advertisements
- General notifications
- Informational updates

Subject: {subject}

Email Content:
{body}

Return ONLY one word:
Important or Normal

Category:
"""

    result = generate_ai_response(prompt)

    match = re.search(
        r"\b(important|normal)\b",
        result,
        re.IGNORECASE
    )

    if not match:
        raise ValueError(
            f"AI returned an invalid email category: {result}"
        )

    return match.group(1).capitalize()

# =====================================
# 3. EMAIL PRIORITY DETECTION
# =====================================

def detect_email_priority(subject, body):

    prompt = f"""
You are MailMind, an intelligent email priority assistant.

Analyze the email and assign exactly ONE priority level.

HIGH:
- Urgent deadlines approaching
- Interviews or important events happening very soon
- Immediate action required
- Critical payment reminders
- Urgent messages requiring a quick response

MEDIUM:
- Assignments with upcoming deadlines
- Important work that is not immediately urgent
- Meetings scheduled in the future
- Messages requiring attention but not immediate action

LOW:
- Newsletters
- Promotional emails
- General notifications
- Informational updates
- Emails requiring no action

Consider the actual urgency and deadlines mentioned.
Do not classify an email as HIGH merely because it contains
words such as important or urgent.

Subject: {subject}

Email Content:
{body}

Return ONLY one word:
HIGH, MEDIUM or LOW

Priority:
"""

    result = generate_ai_response(prompt)

    match = re.search(
        r"\b(HIGH|MEDIUM|LOW)\b",
        result,
        re.IGNORECASE
    )

    if not match:
        raise ValueError(
            f"AI returned an invalid priority: {result}"
        )

    return match.group(1).upper()
