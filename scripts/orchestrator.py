# scripts/orchestrator.py
import subprocess
import time
import os
import logging
import sys
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def start_watcher():
    logger.info("Starting FileSystem Watcher...")
    watcher_path = Path("scripts/filesystem_watcher.py").absolute()
    process = subprocess.Popen(["python", str(watcher_path)], 
                             stdout=subprocess.PIPE, 
                             stderr=subprocess.PIPE,
                             text=True)
    return process

def run_reasoning_loop():
    """Checks for new tasks in Needs_Action and generates Plan.md files."""
    vault = Path("AI_Employee_Vault")
    needs_action = vault / 'Needs_Action'
    plans_dir = vault / 'Plans'
    
    # Ensure Plans directory exists
    plans_dir.mkdir(parents=True, exist_ok=True)
    
    # Check for new files that don't have a plan yet
    for task_file in needs_action.glob('*.md'):
        # Skip LinkedIn posts if they are already being handled
        if "LINKEDIN_POST" in task_file.name:
            continue
            
        plan_name = f'PLAN_{task_file.stem}.md'
        plan_path = plans_dir / plan_name
        
        if not plan_path.exists():
            logger.info(f"New task detected: {task_file.name}. Triggering reasoning loop...")
            
            # Execute generate_plan skill
            try:
                # Set up PYTHONPATH for the skill
                env = os.environ.copy()
                skills_path = Path("skills").absolute()
                env["PYTHONPATH"] = str(skills_path) + os.pathsep + env.get("PYTHONPATH", "")
                
                # Runner script approach for clean execution
                runner_code = f"""
import sys
from pathlib import Path
sys.path.append(r'{skills_path}')
from generate_plan import generate_plan
generate_plan(Path(r'{task_file.absolute()}'), r'{vault.absolute()}')
"""
                subprocess.run(["python", "-c", runner_code], check=True, env=env)
                logger.info(f"Plan generated successfully for {task_file.name}")
            except Exception as e:
                logger.error(f"Error in reasoning loop for {task_file.name}: {e}")

def run_approval_check():
    """Runs the approval handler skill."""
    logger.info("Checking for approved tasks...")
    approval_script = Path("skills/handle_approval.py").absolute()
    try:
        env = os.environ.copy()
        env["PYTHONPATH"] = str(Path("skills").absolute()) + os.pathsep + env.get("PYTHONPATH", "")
        subprocess.run(["python", str(approval_script)], check=True, env=env)
    except subprocess.CalledProcessError as e:
        logger.error(f"Error running approval check: {e}")

def main():
    logger.info("Starting AI Employee Orchestrator (Silver Tier Mode)...")
    
    # Ensure Vault structure exists
    vault_root = Path("AI_Employee_Vault")
    for folder in ['Needs_Action', 'Approved', 'Done', 'Inbox', 'Plans']:
        (vault_root / folder).mkdir(parents=True, exist_ok=True)
    
    # Start the FileSystem watcher
    watcher_proc = start_watcher()
    
    try:
        while True:
            # 1. Check if watcher is still running
            if watcher_proc.poll() is not None:
                logger.warning("FileSystem Watcher process died. Restarting...")
                watcher_proc = start_watcher()
            
            # 2. Trigger Reasoning Loop (New)
            run_reasoning_loop()
            
            # 3. Run Approval Checks (Publish approved posts)
            run_approval_check()
            
            # 4. Wait before next cycle
            time.sleep(10)
    except KeyboardInterrupt:
        logger.info("Stopping Orchestrator...")
        watcher_proc.terminate()
        watcher_proc.wait()

if __name__ == "__main__":
    main()
