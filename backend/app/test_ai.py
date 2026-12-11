
from app.ai_service import summarize_email

subject = "Internship Interview"

body = """
Dear Candidate,

Your technical interview is scheduled for Monday at 10 AM.

Please bring your updated resume and join the meeting
10 minutes early.

Regards,
HR Team
"""

try:
    summary = summarize_email(subject, body)

    print("\n========== MAILMIND AI SUMMARY ==========\n")
    print(summary)

except Exception as error:
    print("AI summarization failed:", error)
