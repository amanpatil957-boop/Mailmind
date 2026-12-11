
from app.ai_service import classify_email

print("MailMind Classification Test Started!")

# Test 1: Important email
subject1 = "Technical Interview Scheduled"

body1 = """
Your technical interview is scheduled for Monday at 10 AM.
Please bring your updated resume.
"""

# Test 2: Normal email
subject2 = "Weekly Newsletter"

body2 = """
Here is your weekly newsletter with the latest articles,
updates and promotional offers.
"""

try:
    category1 = classify_email(subject1, body1)

    print("\nEmail 1:", subject1)
    print("Classification:", category1)

    category2 = classify_email(subject2, body2)

    print("\nEmail 2:", subject2)
    print("Classification:", category2)

    print("\nClassification Test Completed!")

except Exception as error:
    print("\nClassification Test Failed!")
    print("Error:", error)
