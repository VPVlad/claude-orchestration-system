# SMB Share Setup

## Overview

The SMB (Server Message Block) share enables file-based communication between Mac and PC over the local network. This is more reliable than cloud sync services for real-time task handoff.

## Mac Setup (Server)

### 1. Enable File Sharing
1. System Preferences -> Sharing
2. Check "File Sharing"
3. Click "+" under Shared Folders
4. Add the folder to share (e.g., `~/Shared-Workspace`)

### 2. Configure Access
1. Under "Shared Folders", select your folder
2. Under "Users", add who can access
3. Set permissions to "Read & Write"

### 3. Enable SMB
1. Click "Options..." button
2. Check "Share files and folders using SMB"
3. Check your username
4. Enter password if prompted

### 4. Note Your Mac's IP
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```
Or: System Preferences -> Network -> Wi-Fi -> IP Address

Example: `192.168.1.79`

## Windows PC Setup (Client)

### 1. Map Network Drive
```powershell
net use Z: \\192.168.1.79\Shared-Workspace /user:macusername password /persistent:yes
```

Or via File Explorer:
1. This PC -> Map Network Drive
2. Drive: Z:
3. Folder: `\\192.168.1.79\Shared-Workspace`
4. Check "Reconnect at sign-in"
5. Enter Mac credentials

### 2. Verify Connection
```powershell
dir Z:\claude-orchestration
```

## Directory Structure

```
Shared-Workspace/
└── claude-orchestration/
    ├── mac-to-pc/
    │   ├── pending/      # Mac puts tasks here for PC
    │   └── completed/    # PC moves completed tasks here
    ├── pc-to-mac/
    │   ├── pending/      # PC puts tasks here for Mac
    │   └── completed/    # Mac moves completed tasks here
    └── logs/             # Shared log files
```

## Troubleshooting

### Cannot Connect from Windows
1. Check Mac IP: `ping 192.168.1.79`
2. Check firewall: System Preferences -> Security & Privacy -> Firewall
3. Ensure SMB is enabled in Sharing options

### Connection Drops
1. Set static IP on Mac (System Preferences -> Network -> Advanced -> TCP/IP)
2. Add Mac to Windows hosts file if needed

### Permission Denied
1. Check folder permissions on Mac
2. Ensure Windows user has R/W access
3. Try remapping with explicit credentials

### Slow Performance
1. Check network speed: both devices on same WiFi/Ethernet
2. Consider Ethernet for better reliability
3. Avoid putting the Mac to sleep

## Security Notes

- SMB share is only accessible on local network
- Use strong password for Mac account
- Consider setting up a dedicated sharing account
- Keep Mac firewall enabled with File Sharing exception
