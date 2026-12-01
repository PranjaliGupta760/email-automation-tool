import os
import pickle
import base64
from email.message import EmailMessage
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/gmail.compose']

def get_gmail_service():
    creds = None
    # check if token.pickle file exists, which stores the user's access and refresh tokens
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)

    # If there are no (valid) credentials available, let the user log in.

    if not creds or not creds.valid:
        # If the credentials are expired, refresh them. Otherwise, initiate the OAuth flow to get new credentials.
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Initiate the OAuth flow to get new credentials
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
   # Build the Gmail service using the authenticated credentials
    service = build('gmail', 'v1', credentials=creds)
    return service


def create_gmail_draft(service, to, subject, body):
    if not to or not str(to).strip():
        raise ValueError("A recipient email address is required to create a Gmail draft.")
    if not subject or not str(subject).strip():
        raise ValueError("A subject is required to create a Gmail draft.")
    if not body or not str(body).strip():
        raise ValueError("An email body is required to create a Gmail draft.")

    message = EmailMessage()
    message["To"] = str(to).strip()
    message["Subject"] = str(subject).strip()
    message.set_content(str(body))
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    response = service.users().drafts().create(
        userId="me",
        body={"message": {"raw": raw_message}},
    ).execute()
    draft_id = response.get("id")
    if not draft_id:
        raise RuntimeError("Gmail created a draft without returning its draft ID.")
    return draft_id


if __name__ == '__main__':
    service = get_gmail_service()
    print("Gmail authentication successful!")
    profile = service.users().getProfile(userId='me').execute()
    print(f"Logged in as: {profile['emailAddress']}")