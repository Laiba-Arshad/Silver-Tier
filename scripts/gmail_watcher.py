# scripts/gmail_watcher.py
import os
import time
import logging
import base64
from pathlib import Path
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# If modifying these SCOPES, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_gmail_service():
    creds = None
    # The file token.json stores the user's access and refresh tokens.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')
            if not os.path.exists(credentials_path):
                logger.error(f"Gmail credentials file not found at: {credentials_path}")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)

def check_emails(vault_path: str):
    service = get_gmail_service()
    if not service:
        return

    vault = Path(vault_path)
    needs_action = vault / 'Needs_Action'
    needs_action.mkdir(parents=True, exist_ok=True)

    try:
        # Get unread messages
        results = service.users().messages().list(userId='me', q='is:unread').execute()
        messages = results.get('messages', [])

        if not messages:
            logger.info("No new unread emails.")
            return

        for msg in messages:
            msg_id = msg['id']
            # Get full message details
            message = service.users().messages().get(userId='me', id=msg_id).execute()
            
            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown Date')
            
            snippet = message.get('snippet', '')
            
            content = f'''---
type: email
msg_id: {msg_id}
from: {sender}
subject: {subject}
date: {date}
received: {datetime.now().isoformat()}
status: pending
---

# 📧 New Email Received

**From:** {sender}  
**Subject:** {subject}  

## Content Snippet:
{snippet}

## Suggested Actions:
- [ ] Draft a reply
- [ ] Archive email
- [ ] Mark as read
'''
            file_name = f'EMAIL_{msg_id}.md'
            file_path = needs_action / file_name
            
            if not file_path.exists():
                file_path.write_text(content, encoding='utf-8')
                logger.info(f"New email saved to: {file_name}")
                
                # Mark as read (optional - remove 'UNREAD' label)
                # service.users().messages().batchModify(userId='me', body={'ids': [msg_id], 'removeLabelIds': ['UNREAD']}).execute()

    except Exception as e:
        logger.error(f"Error checking Gmail: {e}")

def main():
    vault_root = "AI_Employee_Vault"
    logger.info("Starting Gmail Watcher...")
    while True:
        check_emails(vault_root)
        time.sleep(60) # Check every minute

if __name__ == "__main__":
    main()
