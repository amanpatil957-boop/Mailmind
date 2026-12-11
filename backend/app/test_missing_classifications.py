
from app.email_service import (
    generate_missing_classifications,
    get_all_emails
)

try:

    result = generate_missing_classifications()

    print("\n========== BACKFILL RESULT ==========")
    print("Emails classified:", result["classified"])
    print("Failures:", result["failed"])

    emails = get_all_emails()

    print("\n========== ALL EMAIL CLASSIFICATIONS ==========")

    for email in emails:

        print("\nSubject:", email.get("subject"))

        print("AI Category:", email.get("ai_category"))

        print(
            "Classification Status:",
            email.get("ai_category_status")
        )

        print("-----------------------------------")

except Exception as error:

    print("Verification Failed:", error)
