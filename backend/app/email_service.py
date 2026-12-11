
from datetime import datetime, timezone
from app.database import emails_collection


# =====================================
# DATABASE INDEX
# =====================================

# Prevent duplicate Gmail emails
emails_collection.create_index(
    "gmail_message_id",
    unique=True
)


# =====================================
# HELPER FUNCTIONS
# =====================================

def get_ai_email_content(email):
    """
    Return email body for AI processing.
    Use Gmail snippet if the full body is unavailable.
    """

    body = email.get("body", "")

    if isinstance(body, str) and body.strip():
        return body.strip()

    snippet = email.get("snippet", "")

    if isinstance(snippet, str) and snippet.strip():
        return snippet.strip()

    return ""


def mark_ai_skipped(email, reason="skipped_empty_body"):
    """Mark all AI tasks as skipped when no usable content exists."""

    email["ai_summary"] = ""
    email["ai_summary_status"] = reason

    email["ai_category"] = ""
    email["ai_category_status"] = reason

    email["ai_priority"] = ""
    email["ai_priority_status"] = reason


# =====================================
# SAVE EMAIL
# =====================================

def save_email(email_data):
    """Save a new email or update an existing email."""

    email_data["updated_at"] = datetime.now(timezone.utc)

    result = emails_collection.update_one(
        {"gmail_message_id": email_data["gmail_message_id"]},
        {"$set": email_data},
        upsert=True
    )

    return {
        "success": True,
        "message": "Email saved successfully",
        "inserted": result.upserted_id is not None
    }


# =====================================
# GET ALL EMAILS
# =====================================

def get_all_emails():
    """Retrieve all stored emails."""

    emails = list(
        emails_collection.find().sort("received_at", -1)
    )

    for email in emails:
        email["_id"] = str(email["_id"])

    return emails


# =====================================
# GET ONE EMAIL
# =====================================

def get_email_by_id(gmail_message_id):
    """Retrieve one email using its Gmail message ID."""

    email = emails_collection.find_one(
        {"gmail_message_id": gmail_message_id}
    )

    if email:
        email["_id"] = str(email["_id"])

    return email


# =====================================
# DELETE EMAIL
# =====================================

def delete_email(gmail_message_id):
    """Delete an email from our application database."""

    result = emails_collection.delete_one(
        {"gmail_message_id": gmail_message_id}
    )

    return result.deleted_count > 0


# =====================================
# GMAIL SYNCHRONIZATION
# =====================================

def sync_gmail_emails():
    """
    Fetch Gmail emails, generate summaries,
    classify emails, detect priorities and
    save everything in MongoDB.
    """

    from app.gmail_service import (
        get_gmail_service,
        fetch_recent_emails
    )

    from app.ai_service import (
        summarize_email,
        classify_email,
        detect_email_priority
    )

    service = get_gmail_service()

    fetched_emails = fetch_recent_emails(
        service,
        max_results=10
    )

    saved_count = 0
    updated_count = 0

    summarized_count = 0
    failed_summary_count = 0

    classified_count = 0
    failed_classification_count = 0

    priority_count = 0
    failed_priority_count = 0

    skipped_count = 0

    for email in fetched_emails:

        gmail_message_id = email["gmail_message_id"]

        existing_email = get_email_by_id(gmail_message_id)

        # Check whether email content changed
        content_changed = (
            existing_email is None
            or existing_email.get("subject") != email.get("subject")
            or existing_email.get("body") != email.get("body")
            or existing_email.get("snippet") != email.get("snippet")
        )

        # Get readable body or Gmail snippet
        ai_content = get_ai_email_content(email)

        # =====================================
        # CHECK FOR EMPTY EMAIL CONTENT
        # =====================================

        if not ai_content:

            print(
                f"Skipping AI processing because email "
                f"has no readable content: "
                f"{email.get('subject', 'No subject')}"
            )

            mark_ai_skipped(email)

            result = save_email(email)

            if result["inserted"]:
                saved_count += 1
            else:
                updated_count += 1

            skipped_count += 1

            continue

        # =====================================
        # 1. GENERATE AI SUMMARY
        # =====================================

        if (
            content_changed
            or not existing_email.get("ai_summary")
            or existing_email.get("ai_summary_status") == "skipped_empty_body"
        ):

            try:
                summary = summarize_email(
                    email.get("subject", ""),
                    ai_content
                )

                email["ai_summary"] = summary
                email["ai_summary_status"] = "completed"

                summarized_count += 1

            except Exception as error:

                print(
                    f"AI summarization failed for "
                    f"email {gmail_message_id}: {error}"
                )

                email["ai_summary"] = ""
                email["ai_summary_status"] = "failed"

                failed_summary_count += 1

        else:

            email["ai_summary"] = existing_email["ai_summary"]

            email["ai_summary_status"] = existing_email.get(
                "ai_summary_status",
                "completed"
            )

        # =====================================
        # 2. CLASSIFY EMAIL
        # =====================================

        if (
            content_changed
            or not existing_email.get("ai_category")
            or existing_email.get("ai_category_status") == "skipped_empty_body"
        ):

            try:
                category = classify_email(
                    email.get("subject", ""),
                    ai_content
                )

                email["ai_category"] = category
                email["ai_category_status"] = "completed"

                classified_count += 1

            except Exception as error:

                print(
                    f"AI classification failed for "
                    f"email {gmail_message_id}: {error}"
                )

                email["ai_category"] = ""
                email["ai_category_status"] = "failed"

                failed_classification_count += 1

        else:

            email["ai_category"] = existing_email["ai_category"]

            email["ai_category_status"] = existing_email.get(
                "ai_category_status",
                "completed"
            )

        # =====================================
        # 3. DETECT EMAIL PRIORITY
        # =====================================

        if (
            content_changed
            or not existing_email.get("ai_priority")
            or existing_email.get("ai_priority_status") == "skipped_empty_body"
        ):

            try:
                priority = detect_email_priority(
                    email.get("subject", ""),
                    ai_content
                )

                email["ai_priority"] = priority
                email["ai_priority_status"] = "completed"

                priority_count += 1

            except Exception as error:

                print(
                    f"AI priority detection failed for "
                    f"email {gmail_message_id}: {error}"
                )

                email["ai_priority"] = ""
                email["ai_priority_status"] = "failed"

                failed_priority_count += 1

        else:

            email["ai_priority"] = existing_email["ai_priority"]

            email["ai_priority_status"] = existing_email.get(
                "ai_priority_status",
                "completed"
            )

        # =====================================
        # 4. SAVE EMAIL IN MONGODB
        # =====================================

        result = save_email(email)

        if result["inserted"]:
            saved_count += 1
        else:
            updated_count += 1

    return {
        "success": True,
        "fetched": len(fetched_emails),
        "saved": saved_count,
        "updated": updated_count,
        "summarized": summarized_count,
        "summary_failed": failed_summary_count,
        "classified": classified_count,
        "classification_failed": failed_classification_count,
        "priority_detected": priority_count,
        "priority_failed": failed_priority_count,
        "skipped": skipped_count,
        "message": "Gmail synchronization and all AI processing completed"
    }


# =====================================
# GENERATE MISSING AI SUMMARIES
# =====================================

def generate_missing_summaries():
    """Generate summaries for emails without summaries."""

    from app.ai_service import summarize_email

    missing_emails = emails_collection.find({
        "$and": [
            {
                "$or": [
                    {"ai_summary": {"$exists": False}},
                    {"ai_summary": None},
                    {"ai_summary": ""}
                ]
            },
            {
                "ai_summary_status": {
                    "$ne": "skipped_empty_body"
                }
            }
        ]
    })

    summarized_count = 0
    failed_count = 0
    skipped_count = 0

    for email in missing_emails:

        ai_content = get_ai_email_content(email)

        if not ai_content:

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_summary_status": "skipped_empty_body",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            skipped_count += 1
            continue

        try:
            summary = summarize_email(
                email.get("subject", ""),
                ai_content
            )

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_summary": summary,
                        "ai_summary_status": "completed",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            summarized_count += 1

        except Exception as error:

            print(
                f"Summary generation failed for "
                f"email {email.get('gmail_message_id')}: {error}"
            )

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_summary": "",
                        "ai_summary_status": "failed",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            failed_count += 1

    return {
        "success": True,
        "summarized": summarized_count,
        "failed": failed_count,
        "skipped": skipped_count,
        "message": "Missing email summaries processed"
    }


# =====================================
# GENERATE MISSING AI CLASSIFICATIONS
# =====================================

def generate_missing_classifications():
    """Generate classifications for emails without categories."""

    from app.ai_service import classify_email

    missing_emails = emails_collection.find({
        "$and": [
            {
                "$or": [
                    {"ai_category": {"$exists": False}},
                    {"ai_category": None},
                    {"ai_category": ""}
                ]
            },
            {
                "ai_category_status": {
                    "$ne": "skipped_empty_body"
                }
            }
        ]
    })

    classified_count = 0
    failed_count = 0
    skipped_count = 0

    for email in missing_emails:

        ai_content = get_ai_email_content(email)

        if not ai_content:

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_category_status": "skipped_empty_body",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            skipped_count += 1
            continue

        try:
            category = classify_email(
                email.get("subject", ""),
                ai_content
            )

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_category": category,
                        "ai_category_status": "completed",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            classified_count += 1

        except Exception as error:

            print(
                f"Classification failed for "
                f"email {email.get('gmail_message_id')}: {error}"
            )

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_category": "",
                        "ai_category_status": "failed",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            failed_count += 1

    return {
        "success": True,
        "classified": classified_count,
        "failed": failed_count,
        "skipped": skipped_count,
        "message": "Missing email classifications processed"
    }


# =====================================
# GENERATE MISSING AI PRIORITIES
# =====================================

def generate_missing_priorities():
    """Generate priorities for emails without priorities."""

    from app.ai_service import detect_email_priority

    missing_emails = emails_collection.find({
        "$and": [
            {
                "$or": [
                    {"ai_priority": {"$exists": False}},
                    {"ai_priority": None},
                    {"ai_priority": ""}
                ]
            },
            {
                "ai_priority_status": {
                    "$ne": "skipped_empty_body"
                }
            }
        ]
    })

    priority_count = 0
    failed_count = 0
    skipped_count = 0

    for email in missing_emails:

        ai_content = get_ai_email_content(email)

        if not ai_content:

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_priority_status": "skipped_empty_body",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            skipped_count += 1
            continue

        try:
            priority = detect_email_priority(
                email.get("subject", ""),
                ai_content
            )

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_priority": priority,
                        "ai_priority_status": "completed",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            priority_count += 1

        except Exception as error:

            print(
                f"Priority detection failed for "
                f"email {email.get('gmail_message_id')}: {error}"
            )

            emails_collection.update_one(
                {"_id": email["_id"]},
                {
                    "$set": {
                        "ai_priority": "",
                        "ai_priority_status": "failed",
                        "updated_at": datetime.now(timezone.utc)
                    }
                }
            )

            failed_count += 1

    return {
        "success": True,
        "priority_detected": priority_count,
        "failed": failed_count,
        "skipped": skipped_count,
        "message": "Missing email priorities processed"
    }
