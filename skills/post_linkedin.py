# skills/post_linkedin.py
import logging
import datetime
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def draft_linkedin_post(vault_path: str, content: str = None):
    vault = Path(vault_path)
    needs_action = vault / 'Needs_Action'
    needs_action.mkdir(parents=True, exist_ok=True)
    
    if not content:
        content = "I've just implemented my first autonomous Digital FTE! 🚀 #AI #Automation"

    post_content = f'''---
type: linkedin_post
status: draft
date: {datetime.datetime.now().isoformat()}
---

# 🚀 Transforming Business in 2026!

{content}

#AI #Automation #DigitalFTE #Hackathon
'''
    post_file = needs_action / f'LINKEDIN_POST_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
    post_file.write_text(post_content, encoding='utf-8')
    logger.info(f"LinkedIn post drafted at: {post_file}")
    return post_file

def publish_linkedin_post(file_path: Path):
    """
    Uses Playwright to log in and post on LinkedIn with advanced selector recovery.
    """
    email = os.getenv("LINKEDIN_EMAIL")
    password = os.getenv("LINKEDIN_PASSWORD")

    if not email or not password or email == "your_linkedin_email@gmail.com":
        logger.error("LinkedIn credentials not set in .env file.")
        return False

    try:
        content = file_path.read_text(encoding='utf-8')
        parts = content.split('---')
        if len(parts) < 3:
            logger.error("Invalid post format. Frontmatter missing.")
            return False
            
        post_body = parts[2].strip()
        
        with sync_playwright() as p:
            logger.info("Starting browser for LinkedIn posting...")
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir="./linkedin_session",
                headless=False
            )
            page = browser_context.pages[0]
            
            # Go to LinkedIn
            page.goto("https://www.linkedin.com/login", wait_until="networkidle")
            
            # Check login
            if "feed" not in page.url:
                if page.locator("input#username").is_visible():
                    logger.info("Logging in to LinkedIn...")
                    page.fill("input#username", email)
                    page.fill("input#password", password)
                    page.click("button[type='submit']")
                    page.wait_for_url("**/feed/**", timeout=60000)
            
            logger.info(f"Currently on: {page.url}")
            page.wait_for_load_state("networkidle")
            time.sleep(5) # Give extra time for the share box to render
            
            # Step 1: Click 'Start a post'
            logger.info("Attempting to click 'Start a post'...")
            
            # Try to find the button using multiple common selectors
            trigger_selectors = [
                "button:has-text('Start a post')",
                ".share-box-feed-entry__trigger",
                "button.share-mb-trigger",
                "#main button:has-text('Start a post')",
                "div.share-box-feed-entry__trigger button"
            ]
            
            success_click = False
            for selector in trigger_selectors:
                if page.locator(selector).is_visible(timeout=2000):
                    page.click(selector)
                    success_click = True
                    logger.info(f"Clicked using selector: {selector}")
                    break
            
            # Fallback: Search for any button containing "Start a post"
            if not success_click:
                logger.info("Trying fallback search for 'Start a post' text...")
                buttons = page.locator("button, div[role='button']").all()
                for btn in buttons:
                    text = btn.inner_text().lower()
                    if "start a post" in text:
                        btn.click()
                        success_click = True
                        logger.info("Clicked using fallback text search.")
                        break
            
            if not success_click:
                logger.error("Could not find 'Start a post' button.")
                page.screenshot(path="debug_error.png")
                browser_context.close()
                return False

            # Step 2: Fill content
            logger.info("Waiting for editor...")
            editor = page.wait_for_selector(".ql-editor, div[role='textbox']", timeout=10000)
            editor.fill(post_body)
            time.sleep(2)
            
            # Step 3: Click 'Post'
            logger.info("Attempting to click 'Post' button...")
            post_selectors = [
                "button.share-actions__primary-action",
                "button:has-text('Post')",
                ".share-box_actions button.artdeco-button--primary",
                "div.share-box_actions button"
            ]
            
            success_post = False
            for selector in post_selectors:
                btn = page.locator(selector).first
                if btn.is_visible(timeout=2000) and btn.is_enabled():
                    btn.click()
                    success_post = True
                    logger.info(f"Post button clicked using selector: {selector}")
                    break
            
            # Fallback for Post button
            if not success_post:
                logger.info("Trying fallback search for 'Post' button...")
                buttons = page.locator("button").all()
                for btn in buttons:
                    if btn.inner_text().strip().lower() == "post" and btn.is_enabled():
                        btn.click()
                        success_post = True
                        logger.info("Clicked Post using fallback text search.")
                        break

            if not success_post:
                logger.error("Could not find 'Post' button.")
                page.screenshot(path="debug_post_error.png")
                browser_context.close()
                return False

            time.sleep(5)
            logger.info("SUCCESS: Post has been published to LinkedIn.")
            browser_context.close()
            return True

    except Exception as e:
        logger.error(f"Failed to publish post: {e}")
        return False

if __name__ == "__main__":
    vault_root = "AI_Employee_Vault"
    draft_linkedin_post(vault_root)
