# skills/send_email.py
import os
import base64
import logging
from pathlib import Path
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# SCOPES for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_gmail_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            logger.error("No valid token.json found. Run gmail_watcher.py first to authenticate.")
            return None
    return build('gmail', 'v1', credentials=creds)

def send_email_action(to: str, subject: str, body_text: str):
    """
    Sends an email through the Gmail API.
    """
    service = get_gmail_service()
    if not service:
        return False

    try:
        message = MIMEText(body_text)
        message['to'] = to
        message['subject'] = subject
        
        # Encode the message in base64
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        create_message = {'raw': raw_message}
        
        send_message = (service.users().messages().send(userId='me', body=create_message).execute())
        
        logger.info(f"Email sent successfully! Message ID: {send_message['id']}")
        return True

    except Exception as e:
        logger.error(f"Error sending email: {e}")
        return False

def process_email_approval(file_path: Path):
    """
    Reads an approved file and sends the email if it matches the 'email' type.
    This is meant to be called by handle_approval.py.
    """
    try:
        content = file_path.read_text(encoding='utf-8')
        
        # Simple extraction logic (in a real scenario, use more robust parsing)
        if 'type: email_reply' in content:
            # Placeholder logic for reply (parsing to, subject, and body)
            # Example format in file:
            # ---
            # to: recipient@example.com
            # subject: Reply Subject
            # ---
            # Reply body here
            
            lines = content.split('\n')
            to = ""
            subject = ""
            body_start = 0
            
            for i, line in enumerate(lines):
                if line.startswith('to: '):
                    to = line.replace('to: ', '').strip()
                elif line.startswith('subject: '):
                    subject = line.replace('subject: ', '').strip()
                elif line == '---' and i > 0:
                    body_start = i + 1
                    break
            
            body = '\n'.join(lines[body_start:]).strip()
            
            if to and subject and body:
                return send_email_action(to, subject, body)
            else:
                logger.error("Missing 'to', 'subject', or 'body' in email approval file.")
                return False
        return False

    except Exception as e:
        logger.error(f"Failed to process email approval: {e}")
        return False

if __name__ == "__main__":
    # Test send (only if manually running script)
    # send_email_action("recipient@example.com", "Test Subject", "Hello from AI Employee!")
    pass
