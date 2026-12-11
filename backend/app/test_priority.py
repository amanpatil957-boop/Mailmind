
from app.ai_service import detect_email_priority

# Test 1: High priority
subject1 = "Urgent: Interview Tomorrow"

body1 = """
Your technical interview is scheduled for tomorrow morning.
Please confirm your attendance immediately.
"""

# Test 2: Medium priority
subject2 = "College Assignment Deadline"

body2 = """
Your software engineering assignment must be submitted
next week. Please complete it before the deadline.
"""

# Test 3: Low priority
subject3 = "Weekly Newsletter"

body3 = """
Here are this week's latest articles, updates
and promotional offers.
"""

try:

    print("\n========== MAILMIND PRIORITY TEST ==========")

    priority1 = detect_email_priority(subject1, body1)

    print("\nEmail 1:", subject1)
    print("Priority:", priority1)

    priority2 = detect_email_priority(subject2, body2)

    print("\nEmail 2:", subject2)
    print("Priority:", priority2)

    priority3 = detect_email_priority(subject3, body3)

    print("\nEmail 3:", subject3)
    print("Priority:", priority3)

    print("\nPriority Test Completed!")

except Exception as error:

    print("\nPriority Test Failed!")
    print("Error:", error)
