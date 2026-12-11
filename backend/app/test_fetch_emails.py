
from app.gmail_service import get_gmail_service, fetch_recent_emails

try:
    service = get_gmail_service()

    emails = fetch_recent_emails(service, max_results=10)

    print("\n========== MAILMIND EMAIL TEST ==========\n")

    for email in emails:
        print("Sender:", email["sender"])
        print("Subject:", email["subject"])
        print("Received:", email["received_at"])
        print("Snippet:", email["snippet"])
        print("----------------------------------------")

    print("\nTotal emails fetched:", len(emails))

except Exception as error:
    print("\nEmail Fetch Failed!")
    print("Error:", error)
