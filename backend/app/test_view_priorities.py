
from app.email_service import get_all_emails

emails = get_all_emails()

print("\n========== STORED EMAIL DETAILS ==========")

for email in emails:

    print("\nSubject:", email.get("subject"))
    print("Gmail Message ID:", email.get("gmail_message_id"))

    print("Priority:", email.get("ai_priority"))
    print("Priority Status:", email.get("ai_priority_status"))

    print("Stored Body Length:", len(email.get("body", "")))
    print("Stored Body Preview:", email.get("body", "")[:300])

    print("-----------------------------------")
