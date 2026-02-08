# System Architecture

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER (Mobile/Desktop)                        │
│                                                                     │
│    Discord App                              Telegram App            │
│        │                                         ▲                  │
│        │ Commands                                │ Notifications    │
│        ▼                                         │                  │
└────────┼─────────────────────────────────────────┼──────────────────┘
         │                                         │
         ▼                                         │
┌─────────────────────────────────────────────────────────────────────┐
│                              MAC                                    │
│  ┌─────────────────┐                                               │
│  │  Discord Bot    │──┬──────────────────────────────────────┐     │
│  │  (Node.js)      │  │                                      │     │
│  └─────────────────┘  │                                      │     │
│                       ▼                                      ▼     │
│  ┌─────────────────────────┐      ┌─────────────────────────────┐ │
│  │ Mac Task Queue          │      │ SMB Share                   │ │
│  │ ~/autonomous-claude-    │      │ ~/Shared-Workspace/         │ │
│  │   system/tasks/queue    │      │   claude-orchestration/     │ │
│  └───────────┬─────────────┘      │   mac-to-pc/pending/        │ │
│              │                     └──────────────┬──────────────┘ │
│              ▼                                    │                │
│  ┌─────────────────────────┐                     │                │
│  │ Mac Watcher             │                     │                │
│  │ (Python)                │                     │                │
│  └───────────┬─────────────┘                     │                │
│              │                                    │                │
│              ▼                                    │                │
│  ┌─────────────────────────┐                     │                │
│  │ Claude Code CLI         │                     │                │
│  │ --dangerously-skip-     │                     │                │
│  │   permissions           │                     │                │
│  └───────────┬─────────────┘                     │                │
│              │                                    │                │
│              ▼                                    │                │
│  ┌─────────────────────────┐                     │                │
│  │ Telegram Notifications  │ ◄───────────────────┤                │
│  └─────────────────────────┘                     │                │
└──────────────────────────────────────────────────┼────────────────┘
                                                   │
                              ┌────────────────────┘
                              │ Network (SMB)
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          WINDOWS PC                                 │
│                                                                     │
│  ┌─────────────────────────────┐                                   │
│  │ SMB Share Mount (Z:)        │                                   │
│  │ Z:\claude-orchestration\    │                                   │
│  │   mac-to-pc\pending\        │                                   │
│  └──────────────┬──────────────┘                                   │
│                 │                                                   │
│                 ▼                                                   │
│  ┌─────────────────────────┐                                       │
│  │ PC Watcher              │                                       │
│  │ (Python)                │                                       │
│  └───────────┬─────────────┘                                       │
│              │                                                      │
│              ▼                                                      │
│  ┌─────────────────────────┐                                       │
│  │ Claude Code CLI         │                                       │
│  │ --dangerously-skip-     │                                       │
│  │   permissions           │                                       │
│  └───────────┬─────────────┘                                       │
│              │                                                      │
│              ▼                                                      │
│  ┌─────────────────────────┐     ┌─────────────────────────────┐  │
│  │ Results                 │────►│ Telegram Notifications      │  │
│  │ Z:\pc-to-mac\pending\   │     └─────────────────────────────┘  │
│  └─────────────────────────┘                                       │
└─────────────────────────────────────────────────────────────────────┘
```

## Data Flow

### Mac Task (`!task` or `!task mac`)
1. User sends command via Discord
2. Discord bot creates task file in `~/autonomous-claude-system/tasks/queue/`
3. Mac watcher picks up task
4. Claude Code executes with `--dangerously-skip-permissions`
5. Result written to `tasks/done/`
6. Telegram notification sent to user

### PC Task (`!task pc`)
1. User sends command via Discord
2. Discord bot creates task file in `~/Shared-Workspace/claude-orchestration/mac-to-pc/pending/`
3. File syncs via SMB to PC
4. PC watcher picks up task
5. Claude Code executes with `--dangerously-skip-permissions`
6. Result written to `pc-to-mac/pending/`
7. Telegram notification sent to user

## Components

| Component | Location | Language | Purpose |
|-----------|----------|----------|---------|
| Discord Bot | Mac | Node.js | Command entry point |
| Mac Watcher | Mac | Python | Execute Mac tasks |
| PC Watcher | PC | Python | Execute PC tasks |
| SMB Share | Mac (host) | - | Cross-machine file sync |
| Telegram | Both | API | Notifications |
| Claude Code | Both | CLI | Task execution |

## Configuration Files

| File | Location | Purpose |
|------|----------|---------|
| config.js | Mac | Discord bot config |
| .env | Both | API tokens and credentials |
| watcher.py | Both | Watcher configuration |

## Ports and Network

| Service | Port | Notes |
|---------|------|-------|
| SMB | 445 | Mac file sharing |
| Discord API | 443 | Outbound HTTPS |
| Telegram API | 443 | Outbound HTTPS |
