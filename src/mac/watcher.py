#!/usr/bin/env python3
"""
Cross-computer task watcher for Claude Code orchestration
Watches for tasks from PC and executes them locally
"""

import os
import sys
import time
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

def safe_move(src, dst, retries=5, delay=3):
    """Move file with retries - handles cloud storage locking"""
    for attempt in range(retries):
        try:
            # Wait for cloud sync before operating
            time.sleep(1)
            # Copy first
            shutil.copy2(src, dst)
            time.sleep(1)  # Let cloud sync the copy
            # Then delete source
            try:
                os.remove(src)
            except OSError:
                # If delete fails, file exists in both places - that's ok
                pass
            return True
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                raise OSError(f"safe_move failed after {retries} attempts: {e}")
    return False

# Full path to claude (for when running via launchd/nohup)
CLAUDE_PATH = os.path.expanduser("~/.npm-global/bin/claude")

# Ensure PATH includes common locations for node, etc.
os.environ['PATH'] = os.pathsep.join([
    '/usr/local/bin',
    '/opt/homebrew/bin',
    os.path.expanduser('~/.npm-global/bin'),
    os.path.expanduser('~/.nvm/versions/node/v20.11.0/bin'),  # Common NVM path
    os.environ.get('PATH', '')
])

# Add orchestration dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Try to import notifications
try:
    from notify import notify, send_completion, send_error
    HAS_NOTIFY = True
except ImportError:
    HAS_NOTIFY = False
    def notify(t, m): print(f"[NOTIFY] {t}: {m}")
    def send_completion(t, s, **kw): print(f"[COMPLETE] {t}: {s}")
    def send_error(t, e, **kw): print(f"[ERROR] {t}: {e}")

# Configuration - use SMB share (local network, no cloud sync issues)
ORCH_ROOT = os.getenv(
    'ORCHESTRATION_ROOT',
    os.path.expanduser("~/Shared-Workspace/claude-orchestration")
)
WATCH_DIR = os.path.join(ORCH_ROOT, "pc-to-mac/pending")
PROCESSING_DIR = os.path.join(ORCH_ROOT, "pc-to-mac/processing")
COMPLETED_DIR = os.path.join(ORCH_ROOT, "pc-to-mac/completed")
FAILED_DIR = os.path.join(ORCH_ROOT, "pc-to-mac/failed")
LOG_DIR = os.path.join(ORCH_ROOT, "logs")

# Ensure dirs exist
for d in [WATCH_DIR, PROCESSING_DIR, COMPLETED_DIR, FAILED_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)


def log(msg):
    ts = datetime.now().isoformat()
    line = f"[{ts}] [MAC] {msg}"
    print(line)
    log_file = os.path.join(LOG_DIR, f"mac-{datetime.now().strftime('%Y-%m-%d')}.log")
    with open(log_file, 'a') as f:
        f.write(line + '\n')


def execute_task(task_file):
    """Execute a task file. Returns True on success, False on failure."""
    task_name = os.path.basename(task_file)
    log(f"📥 New task: {task_name}")
    notify("Task Received", f"Processing: {task_name}")

    try:
        # Read file in place - no move needed yet
        # Wait for sync to complete
        time.sleep(2)

        # Check file still exists and is readable
        if not os.path.exists(task_file):
            log(f"⚠️ File disappeared: {task_name}")
            return False

        with open(task_file, 'r') as f:
            task_content = f.read()

        if not task_content.strip():
            log(f"⚠️ Empty file: {task_name}")
            return False

        # Execute with Claude Code (no-prompt mode)
        log(f"🚀 Executing: {task_name}")
        start = time.time()
        result = subprocess.run(
            [CLAUDE_PATH, '-p', '--dangerously-skip-permissions', task_content],
            capture_output=True,
            text=True,
            timeout=3600  # 1 hour timeout
        )
        duration = time.time() - start

        # Create result
        result_name = task_name.replace('.md', '-result.md')
        result_content = f"""# Task Result: {task_name}
## Completed: {datetime.now().isoformat()}
## Duration: {duration:.1f}s
## Status: {'SUCCESS' if result.returncode == 0 else 'FAILED'}

## Output
```
{result.stdout[:5000]}
```

## Errors
```
{result.stderr[:2000] if result.stderr else 'None'}
```
"""

        # Write result for PC
        result_path = os.path.join(ORCH_ROOT, "mac-to-pc/pending", result_name)
        with open(result_path, 'w') as f:
            f.write(result_content)

        # Move original to completed (only file move, at the end)
        time.sleep(1)
        safe_move(task_file, os.path.join(COMPLETED_DIR, task_name))

        log(f"✅ Completed: {task_name} in {duration:.1f}s")
        send_completion(task_name, f"Task executed in {duration:.1f}s")
        return True

    except subprocess.TimeoutExpired:
        log(f"⏰ Timeout: {task_name}")
        safe_move(task_file, os.path.join(FAILED_DIR, task_name))
        send_error(task_name, "Task timed out after 1 hour")
        return False

    except Exception as e:
        log(f"❌ Failed: {task_name} - {e}")
        # Move to failed if file still exists
        if os.path.exists(task_file):
            try:
                safe_move(task_file, os.path.join(FAILED_DIR, task_name))
            except:
                pass  # Best effort
        send_error(task_name, str(e))
        return False


def main():
    log("🖥️ Mac Orchestration Watcher Starting...")
    log(f"📁 Watching: {WATCH_DIR}")
    notify("Watcher Started", f"Monitoring for tasks from PC\n\n{WATCH_DIR}")

    # Process existing pending tasks
    for task in Path(WATCH_DIR).glob('*.md'):
        execute_task(str(task))

    # Watch for new tasks (simple polling)
    log("👀 Watching for new tasks...")
    seen = set()

    while True:
        try:
            for task in Path(WATCH_DIR).glob('*.md'):
                task_path = str(task)
                if task_path not in seen:
                    time.sleep(1)  # Let file finish writing/syncing
                    if execute_task(task_path):
                        seen.add(task_path)  # Only mark seen on success
                    else:
                        # Failed - wait before retry
                        time.sleep(5)
            time.sleep(2)
        except KeyboardInterrupt:
            log("🛑 Watcher stopped")
            break
        except Exception as e:
            log(f"⚠️ Watcher error: {e}")
            time.sleep(5)


if __name__ == "__main__":
    main()
