"""JSON configuration for the MiniOpenClaw gateway."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_PATH = Path.home() / ".miniopenclaw" / "config.json"

DEFAULT_CONFIG = {
    "telegram": {"bot_token": "", "allow_from": []},
    "heartbeat": {
        "enabled": True,
        "interval": "30m",
        "active_hours_start": "09:00",
        "active_hours_end": "22:00",
        "channel": "telegram",
        "chat_id": "",
    },
}

SETUP_INSTRUCTIONS = """
No Telegram bot token found.
1. Message @BotFather on Telegram and create a bot.
2. Message @userinfobot to find your Telegram user ID.
3. Edit ~/.miniopenclaw/config.json:

{
  "telegram": {"bot_token": "YOUR_BOT_TOKEN", "allow_from": ["YOUR_TELEGRAM_USER_ID"]},
  "heartbeat": {
    "enabled": true,
    "interval": "30m",
    "active_hours_start": "09:00",
    "active_hours_end": "22:00",
    "channel": "telegram",
    "chat_id": "YOUR_TELEGRAM_USER_ID"
  }
}
"""


@dataclass
class TelegramConfig:
    bot_token: str = ""
    allow_from: list[str] = field(default_factory=list)


@dataclass
class HeartbeatConfig:
    enabled: bool = True
    interval: str = "30m"
    active_hours_start: str = "09:00"
    active_hours_end: str = "22:00"
    channel: str = "telegram"
    chat_id: str = ""


@dataclass
class AppConfig:
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    heartbeat: HeartbeatConfig = field(default_factory=HeartbeatConfig)


def load_config() -> AppConfig:
    if not CONFIG_PATH.exists():
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CONFIG_PATH.write_text(json.dumps(DEFAULT_CONFIG, indent=2), encoding="utf-8")
        print(f"Created default config at {CONFIG_PATH}")

    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not load config {CONFIG_PATH}: {exc}") from exc

    config = AppConfig(
        telegram=TelegramConfig(**data.get("telegram", {})),
        heartbeat=HeartbeatConfig(**data.get("heartbeat", {})),
    )
    if not config.telegram.bot_token:
        print(SETUP_INSTRUCTIONS)
        raise SystemExit(1)
    return config
