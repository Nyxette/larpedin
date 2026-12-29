import base64
import os.path
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
ALERT_QUERY = "from:(jobalerts-noreply@linkedin.com OR jobalert@indeed.com OR alert@indeed.com OR do-not-reply@indeed.com OR donotreply@jobalert.indeed.com OR naukrialerts@naukri.com OR resdex@naukri.com)"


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
    return base64.urlsafe_b64decode(result["raw"])


def save_email(message_id, content):
    path = Path("data/raw") / f"{message_id}.eml"
    path.write_bytes(content)
    return path


if __name__ == "__main__":
    service = get_service()
    ids = find_message_ids(service, ALERT_QUERY)
    print(len(ids), "emails found")
    for id in ids:
        email_content = download_email(service, id)
        save_email(id, email_content)
