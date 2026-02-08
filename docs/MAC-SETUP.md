# Mac Setup Guide

## Prerequisites
- Node.js (v18+)
- Python 3.9+
- Claude Code CLI (`npm install -g @anthropic-ai/claude-code`)
- Discord bot token

## Directory Structure

```
~/claude-orchestration/
  ├── watcher.py          # Main watcher script
  ├── create_task.py      # CLI for creating tasks
  ├── notify.py           # Telegram notifications
  ├── .env                 # Environment variables
  └── logs/                # Log files

~/autonomous-claude-system/
  ├── src/
  │   └── discord-bot/
  │       └── index.js    # Discord bot
  └── config/
      └── config.js       # Configuration

~/Shared-Workspace/claude-orchestration/   # SMB share mount point
  ├── mac-to-pc/
  │   ├── pending/        # Tasks for PC to pick up
  │   └── completed/      # PC completed tasks
  ├── pc-to-mac/
  │   ├── pending/        # Tasks for Mac to pick up
  │   └── completed/      # Mac completed tasks
  └── logs/
```

## Environment Variables (.env)

```bash
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_chat_id
DISCORD_BOT_TOKEN=your_discord_bot_token
DISCORD_AUTHORIZED_USERS=your_discord_user_id
```

## Running the System

### Start Mac Watcher
```bash
cd ~/claude-orchestration
nohup python watcher.py > watcher.stdout.log 2> watcher.stderr.log &
```

### Start Discord Bot
```bash
cd ~/autonomous-claude-system/src/discord-bot
nohup npm start > ~/discord-bot.log 2>&1 &
```

### Keep Mac Awake
```bash
caffeinate -s &
```

## Stopping the System

```bash
# Stop watcher
pkill -f watcher.py

# Stop Discord bot
pkill -f "node.*discord"
```

## Testing

### Test Claude No-Prompt Execution
```bash
echo "What is 2+2? Reply with just the number." | claude -p --dangerously-skip-permissions
```

### Test Creating a PC Task
```bash
python ~/claude-orchestration/create_task.py pc "Test task for PC"
ls ~/Shared-Workspace/claude-orchestration/mac-to-pc/pending/
```

### Test Telegram Notifications
```bash
curl -s -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
  -d "chat_id=$TELEGRAM_CHAT_ID" \
  -d "text=Test notification"
```

## Troubleshooting

### Watcher Not Picking Up Tasks
1. Check if watcher is running: `pgrep -f watcher.py`
2. Check logs: `tail -f ~/claude-orchestration/logs/mac-*.log`
3. Verify SMB share is mounted: `ls ~/Shared-Workspace/claude-orchestration`

### Discord Bot Not Responding
1. Check if bot is running: `pgrep -f "node.*discord"`
2. Check logs: `tail -f ~/discord-bot.log`
3. Verify bot token in config

### Claude Command Hanging
1. Ensure using `--dangerously-skip-permissions` flag
2. Check Claude is authenticated: `claude --version`
