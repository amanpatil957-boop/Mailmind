
from app.email_service import generate_missing_priorities

try:

    result = generate_missing_priorities()

    print("\n========== MISSING PRIORITIES RESULT ==========")

    print("Success:", result["success"])
    print("Emails processed:", result["priority_detected"])
    print("Failures:", result["failed"])
    print("Message:", result["message"])

except Exception as error:

    print("\nPriority Backfill Failed!")
    print("Error:", error)
