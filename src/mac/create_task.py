#!/usr/bin/env python3
"""
Create tasks for Mac or PC
Usage: python create_task.py pc "Check GPU status"
       python create_task.py mac "Run tests"
"""

import os
import sys
from datetime import datetime

# Configuration - use Google Drive
ORCH_ROOT = os.getenv(
    'ORCHESTRATION_ROOT',
    os.path.expanduser("~/Shared-Workspace/claude-orchestration")
)


def create_task(target, description, priority="medium"):
    """Create a task file for the specified target (mac or pc)"""
    if target.lower() == "pc":
        task_dir = os.path.join(ORCH_ROOT, "mac-to-pc/pending")
    else:
        task_dir = os.path.join(ORCH_ROOT, "pc-to-mac/pending")

    os.makedirs(task_dir, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    task_id = f"task-{ts}"
    task_file = os.path.join(task_dir, f"{task_id}.md")

    content = f"""# Task: {task_id}
## Created: {datetime.now().isoformat()}
## From: {'mac' if target.lower() == 'pc' else 'pc'}
## To: {target.lower()}
## Priority: {priority}

## Instructions
{description}

## On Completion
Write results to completed folder.
"""

    with open(task_file, 'w') as f:
        f.write(content)

    print(f"✅ Created: {task_file}")
    return task_file


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python create_task.py [mac|pc] 'description'")
        print("\nExamples:")
        print("  python create_task.py pc 'Check GPU temperature'")
        print("  python create_task.py mac 'Run unit tests'")
        sys.exit(1)

    target = sys.argv[1]
    description = sys.argv[2]
    priority = sys.argv[3] if len(sys.argv) > 3 else "medium"

    create_task(target, description, priority)
