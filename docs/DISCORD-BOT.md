# Discord Bot Documentation

## Overview

The Discord bot is the main entry point for task creation. It runs on the Mac and:
- Receives commands from authorized Discord users
- Routes tasks to Mac or PC based on command
- Provides status updates and task history

## Commands

| Command | Description |
|---------|-------------|
| `!task <desc>` | Create task for Mac (default) |
| `!task mac <desc>` | Create task for Mac explicitly |
| `!task pc <desc>` | Create task for Windows PC |
| `!status` | Check system status |
| `!queue` | View pending tasks |
| `!history` | View completed tasks |
| `!help` | Show help message |

## PC Routing

When a user sends `!task pc <description>`:

1. Bot creates a task file in `~/Shared-Workspace/claude-orchestration/mac-to-pc/pending/`
2. Filename format: `discord-task-<timestamp>.md`
3. PC watcher picks up the file
4. PC executes with Claude Code
5. Result written to `pc-to-mac/pending/`
6. Telegram notification sent

## Task File Format

```markdown
# Discord Task for PC

**From:** Discord
**Time:** 2024-02-07T12:00:00Z
**Requested By:** username
**Task ID:** abc12345

## Task
The task description here

## Instructions
Execute with Claude Code. Full autonomy granted.
Send Telegram notification when complete.
```

## Configuration

### Required Environment Variables
```
DISCORD_BOT_TOKEN=your_bot_token
DISCORD_AUTHORIZED_USERS=user_id_1,user_id_2
```

### Getting Your Discord User ID
1. Enable Developer Mode in Discord settings
2. Right-click your username
3. Click "Copy User ID"

## File Locations

- Bot code: `~/autonomous-claude-system/src/discord-bot/index.js`
- Config: `~/autonomous-claude-system/config/config.js`
- Log output: `~/discord-bot.log`

## Starting the Bot

```bash
cd ~/autonomous-claude-system/src/discord-bot
nohup npm start > ~/discord-bot.log 2>&1 &
```

## Stopping the Bot

```bash
pkill -f "node.*discord"
```

## Restarting After Changes

```bash
pkill -f "node.*discord" || true
cd ~/autonomous-claude-system/src/discord-bot
nohup npm start > ~/discord-bot.log 2>&1 &
```
