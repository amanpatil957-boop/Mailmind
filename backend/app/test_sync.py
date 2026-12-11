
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

    print("\n========== AI CLASSIFICATION RESULT ==========")

    print("Emails classified:", result["classified"])
    print("Classification failures:", result["classification_failed"])

    print("\n========== AI PRIORITY RESULT ==========")

    print("Priorities detected:", result["priority_detected"])
    print("Priority failures:", result["priority_failed"])

    emails = get_all_emails()

    print("\n========== ALL STORED AI RESULTS ==========")

    for email in emails:

        print("\nSubject:", email.get("subject", "No subject"))

        print("AI Summary:", email.get("ai_summary", "Not summarized"))
        print("Summary Status:", email.get("ai_summary_status", "Not available"))

        print("AI Category:", email.get("ai_category", "Not classified"))
        print("Classification Status:", email.get("ai_category_status", "Not available"))

        print("AI Priority:", email.get("ai_priority", "Not detected"))
        print("Priority Status:", email.get("ai_priority_status", "Not available"))

        print("-----------------------------------")

except Exception as error:

    print("\nGmail Sync Failed!")
    print("Error:", error)
