
from app.email_service import sync_gmail_emails

try:
    result = sync_gmail_emails()

    print("\n========== MAILMIND SYNC RESULT ==========")

    print("Success:", result["success"])
    print("Fetched:", result["fetched"])
    print("New emails saved:", result["saved"])
    print("Existing emails updated:", result["updated"])
    print("Message:", result["message"])

except Exception as error:
    print("\nGmail Sync Failed!")
    print("Error:", error)
