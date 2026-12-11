
import base64
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

BASE_DIR = Path(__file__).resolve().parents[1]
CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"


def get_gmail_service():
    creds = None

    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    "credentials.json not found in backend folder"
                )

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w", encoding="utf-8") as token:
            token.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)

    print("MailMind connected to Gmail successfully!")
    return service


def decode_email_body(payload):

    mime_type = payload.get("mimeType", "")
    body_data = payload.get("body", {}).get("data")

    # Extract plain text
    if mime_type == "text/plain" and body_data:
        decoded = base64.urlsafe_b64decode(body_data)
        return decoded.decode("utf-8", errors="replace")

    # Extract HTML and convert it into readable text
    if mime_type == "text/html" and body_data:
        decoded = base64.urlsafe_b64decode(body_data)
        html_content = decoded.decode("utf-8", errors="replace")

        soup = BeautifulSoup(html_content, "html.parser")

        return soup.get_text(separator=" ", strip=True)

    # Check nested MIME parts
    parts = payload.get("parts", [])

    # Prefer plain text over HTML
    for part in parts:
        if part.get("mimeType") == "text/plain":
            result = decode_email_body(part)
            if result:
                return result

    for part in parts:
        result = decode_email_body(part)
        if result:
            return result

    return ""

def fetch_recent_emails(service, max_results=10):
    response = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        maxResults=max_results
    ).execute()

    messages = response.get("messages", [])
    email_list = []

    for message in messages:
        email_data = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        payload = email_data.get("payload", {})
        headers = payload.get("headers", [])

        header_data = {
            header["name"].lower(): header["value"]
            for header in headers
        }

        internal_date = email_data.get("internalDate")

        received_at = (
            datetime.fromtimestamp(
                int(internal_date) / 1000,
                tz=timezone.utc
            )
            if internal_date else None
        )

        email_list.append({
            "gmail_message_id": email_data["id"],
            "thread_id": email_data.get("threadId"),
            "sender": header_data.get("from", ""),
            "subject": header_data.get("subject", "(No Subject)"),
            "received_at": received_at,
            "snippet": email_data.get("snippet", ""),
            "body": decode_email_body(payload)
        })

    print(f"Fetched {len(email_list)} emails from Gmail.")
    return email_list
