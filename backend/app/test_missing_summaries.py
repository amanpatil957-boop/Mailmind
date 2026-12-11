
from app.email_service import generate_missing_summaries

try:
    result = generate_missing_summaries()

    print("\n========== MISSING AI SUMMARIES RESULT ==========")

    print("Success:", result["success"])
    print("Summaries generated:", result["summarized"])
    print("Failed:", result["failed"])
    print("Message:", result["message"])

except Exception as error:
    print("\nBackfill Failed!")
    print("Error:", error)
