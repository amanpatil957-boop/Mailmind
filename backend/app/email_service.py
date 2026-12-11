
from datetime import datetime, timezone
from app.database import emails_collection


# Create a unique index to prevent duplicate Gmail emails
emails_collection.create_index(
    "gmail_message_id",
    unique=True
)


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


def get_all_emails():
    """Retrieve all stored emails."""

    emails = list(
        emails_collection.find().sort("received_at", -1)
    )

    for email in emails:
        email["_id"] = str(email["_id"])

    return emails


def get_email_by_id(gmail_message_id):
    """Retrieve one email using its Gmail message ID."""

    email = emails_collection.find_one(
        {"gmail_message_id": gmail_message_id}
    )

    if email:
        email["_id"] = str(email["_id"])

    return email


def delete_email(gmail_message_id):
    """Delete an email from our application database."""

    result = emails_collection.delete_one(
        {"gmail_message_id": gmail_message_id}
    )

    return result.deleted_count > 0


def sync_gmail_emails():
    """
    Fetch Gmail emails, generate AI summaries,
    and save everything in MongoDB.
    """

    from app.gmail_service import (
        get_gmail_service,
        fetch_recent_emails
    )

    from app.ai_service import summarize_email

    service = get_gmail_service()

    fetched_emails = fetch_recent_emails(
        service,
        max_results=10
    )

    saved_count = 0
    updated_count = 0
    summarized_count = 0
    failed_summary_count = 0

    for email in fetched_emails:

        gmail_message_id = email["gmail_message_id"]

        existing_email = get_email_by_id(gmail_message_id)

        # Check whether the email is new or its content changed
        content_changed = (
            existing_email is None
            or existing_email.get("subject") != email.get("subject")
            or existing_email.get("body") != email.get("body")
        )

        # Generate a summary only when needed
        if (
            content_changed
            or not existing_email.get("ai_summary")
        ):

            try:
                summary = summarize_email(
                    email.get("subject", ""),
                    email.get("body", "")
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
            # Preserve the existing summary
            email["ai_summary"] = existing_email["ai_summary"]

            email["ai_summary_status"] = existing_email.get(
                "ai_summary_status",
                "completed"
            )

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
        "message": "Gmail synchronization and AI summarization completed"
    }


def generate_missing_summaries():
    """
    Find existing MongoDB emails without AI summaries
    and generate the missing summaries.
    """

    from app.ai_service import summarize_email

    missing_emails = emails_collection.find({
        "$or": [
            {"ai_summary": {"$exists": False}},
            {"ai_summary": None},
            {"ai_summary": ""}
        ]
    })

    summarized_count = 0
    failed_count = 0

    for email in missing_emails:

        try:
            summary = summarize_email(
                email.get("subject", ""),
                email.get("body", "")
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
        "message": "Missing email summaries processed"
    }
