
from datetime import datetime, timezone
from app.database import emails_collection

result = emails_collection.update_one(
    {"gmail_message_id": "mailmind_test_001"},
    {
        "$set": {
            "ai_summary": "",
            "ai_summary_status": "skipped_empty_body",

            "ai_category": "",
            "ai_category_status": "skipped_empty_body",
            "classification_status": "skipped_empty_body",

            "ai_priority": "",
            "ai_priority_status": "skipped_empty_body",

            "updated_at": datetime.now(timezone.utc)
        }
    }
)

print("\n========== TEST EMAIL CORRECTION ==========")
print("Matched records:", result.matched_count)
print("Modified records:", result.modified_count)

if result.matched_count == 1:
    print("Test email corrected successfully.")
else:
    print("Expected test email was not found.")
