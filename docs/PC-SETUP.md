# PC (Windows) Setup Guide

## Prerequisites
- Python 3.9+ (from Microsoft Store or python.org)
- Claude Code CLI
- Network access to Mac's SMB share

## Claude Code Installation

```powershell
npm install -g @anthropic-ai/claude-code
```

## Directory Structure

```
%USERPROFILE%\Shared-Workspace\claude-orchestration\
  ├── mac-to-pc\
  │   ├── pending\       # Tasks from Mac to execute
  │   └── completed\     # Completed task results
  ├── pc-to-mac\
  │   ├── pending\       # Tasks to send to Mac
  │   └── completed\     # Results from Mac
  └── logs\

%USERPROFILE%\claude-orchestration\
  ├── watcher.py         # PC watcher script
  ├── create_task.py     # CLI for creating tasks
  └── .env               # Environment variables
```

## Mount SMB Share

### Via File Explorer
1. Open File Explorer
2. Right-click "This PC" -> "Map Network Drive"
3. Drive: Z: (or any)
4. Folder: `\\192.168.1.79\Shared-Workspace`
5. Check "Reconnect at sign-in"

### Via PowerShell
```powershell
net use Z: \\192.168.1.79\Shared-Workspace /persistent:yes
```

## Environment Variables

Create `.env` file:
```
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
ORCHESTRATION_ROOT=Z:\claude-orchestration
```

Or set system environment variables in Windows Settings.

## Watcher Configuration

Update paths in watcher.py:
```python
ORCH_ROOT = os.getenv(
    'ORCHESTRATION_ROOT',
    os.path.expanduser("~/Shared-Workspace/claude-orchestration")  # Windows: Z:\claude-orchestration
)
WATCH_DIR = os.path.join(ORCH_ROOT, "mac-to-pc/pending")  # PC watches for tasks FROM Mac
```

## Running the Watcher

### PowerShell
```powershell
cd $env:USERPROFILE\claude-orchestration
python watcher.py
```

### As Background Task
```powershell
Start-Process -WindowStyle Hidden python watcher.py
```

### As Startup Task
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: "At startup"
4. Action: Start a program
5. Program: `python`
6. Arguments: `watcher.py`
7. Start in: `%USERPROFILE%\claude-orchestration`

## Testing

### Test Claude No-Prompt Execution
```powershell
echo "What is 2+2? Reply with just the number." | claude -p --dangerously-skip-permissions
```

### Check Pending Tasks
```powershell
dir Z:\claude-orchestration\mac-to-pc\pending
```

### Test Telegram
```powershell
curl -X POST "https://api.telegram.org/bot$env:TELEGRAM_BOT_TOKEN/sendMessage" -d "chat_id=$env:TELEGRAM_CHAT_ID" -d "text=PC test"
```

## Troubleshooting

### SMB Share Not Accessible
1. Check Mac IP hasn't changed: ping 192.168.1.79
2. Ensure Mac sharing is enabled: System Preferences -> Sharing
3. Reconnect: `net use Z: /delete` then reconnect

### Claude Not Found
1. Ensure npm is in PATH
2. Run: `npm install -g @anthropic-ai/claude-code`
3. Verify: `claude --version`

### Permission Errors
Run PowerShell as Administrator if needed.
