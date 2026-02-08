#!/usr/bin/env python3
"""
Mobile notification system for Claude Code
Uses Telegram Bot API
"""

import os
import time
import requests

# Load from environment or use defaults
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')


def notify(title, message, urgent=False):
    """Send notification to phone"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"📱 [NO TELEGRAM] {title}: {message}")
        return False

    emoji = '🚨' if urgent else '🤖'
    text = f"{emoji} *{title}*\n\n{message}"

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_notification": not urgent
    }

    try:
        response = requests.post(url, data=data, timeout=10)
        return response.status_code == 200
    except Exception as e:
        print(f"Notification error: {e}")
        return False


def request_approval(title, message, timeout=300):
    """
    Request approval with Approve/Deny buttons
    Returns True if approved, False if denied or timeout
    """
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"📱 [NO TELEGRAM] Auto-skipping approval: {title}")
        return False

    keyboard = {
        "inline_keyboard": [[
            {"text": "✅ Approve", "callback_data": "approve"},
            {"text": "❌ Deny", "callback_data": "deny"}
        ]]
    }

    text = f"🔐 *APPROVAL NEEDED*\n\n*{title}*\n\n{message}\n\n⏰ Waiting {timeout//60}m for response..."

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    try:
        response = requests.post(url, json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text,
            "parse_mode": "Markdown",
            "reply_markup": keyboard
        }, timeout=10)

        if response.status_code != 200:
            return False

        message_id = response.json()["result"]["message_id"]

        # Poll for response
        start_time = time.time()
        last_update_id = 0

        while time.time() - start_time < timeout:
            updates_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
            updates_response = requests.get(
                updates_url,
                params={"offset": last_update_id + 1, "timeout": 10},
                timeout=15
            )

            if updates_response.status_code != 200:
                time.sleep(2)
                continue

            for update in updates_response.json().get("result", []):
                last_update_id = update["update_id"]

                if "callback_query" in update:
                    callback = update["callback_query"]
                    callback_data = callback.get("data")

                    # Answer callback
                    requests.post(
                        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/answerCallbackQuery",
                        data={"callback_query_id": callback["id"]}
                    )

                    # Update message
                    result_text = "✅ *APPROVED*" if callback_data == "approve" else "❌ *DENIED*"
                    requests.post(
                        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/editMessageText",
                        data={
                            "chat_id": TELEGRAM_CHAT_ID,
                            "message_id": message_id,
                            "text": f"{result_text}\n\n*{title}*\n\n{message}",
                            "parse_mode": "Markdown"
                        }
                    )

                    return callback_data == "approve"

            time.sleep(1)

        # Timeout
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/editMessageText",
            data={
                "chat_id": TELEGRAM_CHAT_ID,
                "message_id": message_id,
                "text": f"⏰ *TIMEOUT*\n\n*{title}*\n\nNo response, skipping.",
                "parse_mode": "Markdown"
            }
        )
        return False

    except Exception as e:
        print(f"❌ Approval error: {e}")
        return False


def send_progress(title, current, total, detail=""):
    """Send progress update"""
    pct = int((current / total) * 100)
    bar = "█" * (pct // 10) + "░" * (10 - pct // 10)
    text = f"{bar} {pct}%\n{current}/{total} complete"
    if detail:
        text += f"\n\n{detail}"
    notify(f"📊 {title}", text)


def send_completion(task, summary, files=None, duration=None):
    """Send job completion notification"""
    text = summary
    if duration:
        text += f"\n\n⏱️ {duration}"
    if files:
        text += f"\n\n📁 {len(files)} files changed"
    notify(f"✅ {task} Complete", text)


def send_error(title, error, action=""):
    """Send error notification"""
    text = f"*Error:* {error}"
    if action:
        text += f"\n\n*Action:* {action}"
    notify(f"❌ {title}", text, urgent=True)


# Test on import
if __name__ == "__main__":
    if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
        result = notify("🎉 Notification System Ready", "Claude Code can now send you updates!")
        print("✅ Test notification sent" if result else "❌ Failed to send")
    else:
        print("❌ Telegram not configured")
        print("   Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables")
        print("\n   To create a bot:")
        print("   1. Message @BotFather on Telegram")
        print("   2. Send /newbot and follow prompts")
        print("   3. Copy the token")
        print("\n   To get chat ID:")
        print("   1. Message your new bot")
        print("   2. Visit: https://api.telegram.org/bot<TOKEN>/getUpdates")
        print("   3. Find your chat id in the response")
