# Silver Tier AI Employee Implementation

This project implements the Silver Tier requirements for the Digital FTE Hackathon 2026.

## Folder Structure
- `AI_Employee_Vault/`: The central knowledge base and GUI (Obsidian).
  - `/Inbox`: Dropped files for processing.
  - `/Needs_Action`: Items requiring AI reasoning.
  - `/Plans`: Execution plans for multi-step tasks.
  - `/Done`: Completed tasks.
  - `/Approved`: Human-approved actions.
  - `/Rejected`: Human-rejected actions.
  - `/Logs`: Action logs for audit.
  - `/Briefings`: Weekly CEO Briefings.
- `scripts/`: Python Sentinel scripts (Perception Layer).
  - `base_watcher.py`: Abstract base class for all watchers.
  - `filesystem_watcher.py`: Monitors the `/Inbox` folder.
  - `orchestrator.py`: Manages all background processes.
- `skills/`: AI functional modules (Action Layer).
  - `generate_briefing.py`: Creates the Monday morning CEO briefing.
  - `handle_approval.py`: Processes human-approved actions.
  - `post_linkedin.py`: Drafts business updates for social media.

## Setup & Running
1. **Prerequisites**: Python 3.13+, `watchdog` library (`pip install watchdog`).
2. **Start the Orchestrator**:
   ```bash
   python scripts/orchestrator.py
   ```
3. **Trigger AI Skills**:
   Run the scripts in `skills/` to perform specific actions.

## Key Silver Tier Features
- [x] Obsidian vault with Dashboard and Handbook.
- [x] File System Watcher monitoring `/Inbox`.
- [x] LinkedIn business post automation (Drafting).
- [x] Monday Morning CEO Briefing generation.
- [x] Human-in-the-loop (HITL) approval workflow.
- [x] All AI functionality implemented as individual skills.

---
*Created on 2026-03-31*
# Silver-Tier
