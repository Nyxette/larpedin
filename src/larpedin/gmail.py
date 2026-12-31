import base64
import os.path
from datetime import UTC, datetime
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from sqlalchemy import select

from larpedin.db import Session
from larpedin.models import RawEmail, User

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
ALERT_QUERIES = {
    "linkedin": "from:jobalerts-noreply@linkedin.com",
    "indeed": "from:donotreply@jobalert.indeed.com",
}


def get_service():

    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    return service


def find_message_ids(service, query):
    results = service.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])
    return [message["id"] for message in messages]


def download_email(service, message_id):
    result = (
        service.users()
        .messages()
        .get(userId="me", id=message_id, format="raw")
        .execute()
    )
    received_at = datetime.fromtimestamp(int(result["internalDate"]) / 1000, tz=UTC)
    return base64.urlsafe_b64decode(result["raw"]), received_at


def save_email(message_id, content):
    path = Path("data/raw") / f"{message_id}.eml"
    path.write_bytes(content)
    return path


def save_row(session, user, source, message_id, received_at, storage_key):
    session.add(
        RawEmail(
            user_id=user.id,
            source=source,
            message_id=message_id,
            received_at=received_at,
            storage_key=storage_key,
        )
    )
    session.commit()


def already_have(session, message_id):
    return (
        session.scalars(
            select(RawEmail).where(RawEmail.message_id == message_id)
        ).first()
        is not None
    )


def fetch_alerts(session):
    alert_counter = 0
    service = get_service()
    owner = session.scalars(select(User)).one()
    for source, query in ALERT_QUERIES.items():
        message_ids = find_message_ids(service, query)
        print(len(message_ids), "emails found")
        for message_id in message_ids:
            if already_have(session, message_id):
                continue
            email_content, received_at = download_email(service, message_id)
            file_path = save_email(message_id, email_content)
            save_row(
                session,
                owner,
                source,
                message_id,
                received_at,
                file_path.as_posix(),
            )
            alert_counter += 1
    return alert_counter


if __name__ == "__main__":
    with Session() as session:
        fetch_alerts(session)
