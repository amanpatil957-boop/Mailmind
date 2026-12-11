
from app.email_service import sync_gmail_emails, get_all_emails

try:
    result = sync_gmail_emails()

    print("\n========== MAILMIND SYNC RESULT ==========")

    print("Success:", result["success"])
    print("Fetched:", result["fetched"])
    print("New emails saved:", result["saved"])
    print("Existing emails updated:", result["updated"])

    print("\n========== AI SUMMARIZATION RESULT ==========")

    print("Emails summarized:", result["summarized"])
    print("Summary failures:", result["summary_failed"])

    print("Message:", result["message"])

    emails = get_all_emails()

    print("\n========== STORED AI SUMMARIES ==========")

    for email in emails:
        print("Subject:", email.get("subject", "No subject"))
        print("Summary exists:", bool(email.get("ai_summary")))
        print(
            "Summary status:",
            email.get("ai_summary_status", "Not available")
        )
        print("-----------------------------------")

except Exception as error:
    print("\nGmail Sync Failed!")
    print("Error:", error)
