# filesystem_watcher.py  
import time
import shutil
import logging
from pathlib import Path
from watchdog.observers import Observer  
from watchdog.events import FileSystemEventHandler  

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DropFolderHandler(FileSystemEventHandler):  
    def __init__(self, vault_path: str):  
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'  
        self.needs_action.mkdir(parents=True, exist_ok=True)
          
    def on_created(self, event):  
        if event.is_directory:  
            return  
        source = Path(event.src_path)  
        # Avoid infinite recursion if monitoring the same folder
        if source.parent == self.needs_action:
            return

        logger.info(f"New file detected: {source.name}")
        time.sleep(1) # Delay to allow file write to finish
        dest = self.needs_action / f'FILE_{source.name}'  
        try:
            shutil.copy2(source, dest)  
            self.create_metadata(source, dest)  
            logger.info(f"Successfully processed {source.name}")
        except Exception as e:
            logger.error(f"Error processing {source.name}: {e}")
          
    def create_metadata(self, source: Path, dest: Path):  
        meta_path = dest.with_suffix('.md')  
        meta_path.write_text(f'''---  
type: file_drop  
original_name: {source.name}  
size: {source.stat().st_size}  
received: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
status: pending
---

New file dropped for processing.  
''')

def run_filesystem_watcher(watch_dir: str, vault_path: str):
    logger.info(f"Starting FileSystem Watcher on: {watch_dir}")
    event_handler = DropFolderHandler(vault_path)
    observer = Observer()
    observer.schedule(event_handler, watch_dir, recursive=False)
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    import os
    # Create an 'Inbox' folder in the root to watch
    watch_folder = os.path.join(os.getcwd(), "AI_Employee_Vault", "Inbox")
    vault_folder = os.path.join(os.getcwd(), "AI_Employee_Vault")
    run_filesystem_watcher(watch_folder, vault_folder)
