# Claude Orchestration System

Autonomous Mac<->PC orchestration controlled via Discord from mobile.

## Quick Start
- Send `!task mac <something>` - runs on Mac
- Send `!task pc <something>` - runs on Windows PC
- Send `!task <something>` - runs on Mac (default)
- Receive Telegram notifications when complete

## Architecture

```
Discord Bot (Mac)
       |
       v
+------+-------+
|              |
v              v
Mac Watcher    PC Pending (SMB Share)
|              |
v              v
Claude Code    PC Watcher -> Claude Code
|              |
v              v
Telegram <-----+
```

## Components

### Discord Bot (`src/discord-bot/`)
- Receives commands from Discord
- Routes `!task pc` to SMB share for PC pickup
- Routes `!task` and `!task mac` to local Mac queue

### Mac Watcher (`src/mac/watcher.py`)
- Watches `~/Shared-Workspace/claude-orchestration/pc-to-mac/pending/`
- Executes tasks with Claude Code
- Sends results back to PC via SMB share

### PC Watcher (`src/pc/watcher.py`)
- Watches `~/Shared-Workspace/claude-orchestration/mac-to-pc/pending/`
- Executes tasks with Claude Code
- Sends results back to Mac via SMB share

## Documentation
See `/docs` folder for complete setup guides:
- [MAC-SETUP.md](docs/MAC-SETUP.md) - Mac configuration
- [PC-SETUP.md](docs/PC-SETUP.md) - Windows PC configuration
- [DISCORD-BOT.md](docs/DISCORD-BOT.md) - Discord bot details
- [SMB-SHARE.md](docs/SMB-SHARE.md) - Network share setup
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - System diagram

## Status
See [CURRENT-STATUS.md](CURRENT-STATUS.md) for live status.
