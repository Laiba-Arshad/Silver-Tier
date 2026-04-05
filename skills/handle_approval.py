# skills/handle_approval.py
import shutil
import logging
import os
from pathlib import Path
from post_linkedin import publish_linkedin_post
from send_email import process_email_approval

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def process_approvals(vault_path: str):
    vault = Path(vault_path)
    approved_dir = vault / 'Approved'
    rejected_dir = vault / 'Rejected'
    done_dir = vault / 'Done'
    
    # Ensure directories exist
    approved_dir.mkdir(parents=True, exist_ok=True)
    rejected_dir.mkdir(parents=True, exist_ok=True)
    done_dir.mkdir(parents=True, exist_ok=True)
    
    # Process Approved files
    for approved_file in approved_dir.glob('*.md'):
        logger.info(f"Processing approved file: {approved_file.name}")
        
        # Read content to check type
        content = approved_file.read_text(encoding='utf-8')
        
        if 'type: linkedin_post' in content:
            logger.info("Detected LinkedIn post. Publishing...")
            success = publish_linkedin_post(approved_file)
            if not success:
                logger.error("Failed to publish post. Leaving in Approved.")
                continue
        
        elif 'type: email_reply' in content:
            logger.info("Detected email reply. Sending...")
            success = process_email_approval(approved_file)
            if not success:
                logger.error("Failed to send email. Leaving in Approved.")
                continue

        # Move to Done after successful processing
        dest = done_dir / approved_file.name
        shutil.move(str(approved_file), str(dest))
        logger.info(f"Task '{approved_file.stem}' completed and moved to Done.")

    # Process Rejected files
    for rejected_file in rejected_dir.glob('*.md'):
        logger.info(f"Processing rejected file: {rejected_file.name}")
        dest = done_dir / f"REJECTED_{rejected_file.name}"
        shutil.move(str(rejected_file), str(dest))
        logger.info(f"Task '{rejected_file.stem}' was rejected and moved to Done.")

if __name__ == "__main__":
    vault_root = "AI_Employee_Vault"
    process_approvals(vault_root)
