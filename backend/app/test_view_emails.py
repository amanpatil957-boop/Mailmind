
from app.database import emails_collection

print("\n========== STORED EMAIL INSPECTION ==========\n")

emails = emails_collection.find(
    {},
    {
        "_id": 0,
        "gmail_message_id": 1,
        "subject": 1,
        "body": 1,
        "snippet": 1,
        "ai_summary": 1,
        "ai_summary_status": 1,
        "ai_category": 1,
        "ai_category_status": 1,
        "ai_priority": 1,
        "ai_priority_status": 1
    }
)

for email in emails:
    print("Subject:", email.get("subject"))
    print("Gmail ID:", email.get("gmail_message_id"))
    print("Body length:", len(email.get("body", "") or ""))
    print("Snippet length:", len(email.get("snippet", "") or ""))
    print("AI Summary:", email.get("ai_summary"))
    print("Summary Status:", email.get("ai_summary_status"))
    print("AI Category:", email.get("ai_category"))
    print("Classification Status:", email.get("ai_category_status"))
    print("AI Priority:", email.get("ai_priority"))
    print("Priority Status:", email.get("ai_priority_status"))
    print("----------------------------------------")

print("\nInspection completed.")

