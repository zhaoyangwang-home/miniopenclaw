"""Small JSON-backed conversation session store."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class SessionManager:
    def __init__(self, session_id: str, directory: Path | None = None) -> None:
        safe_id = re.sub(r"[^A-Za-z0-9_.-]", "_", session_id)
        self.path = (directory or Path.home() / ".miniopenclaw" / "sessions") / f"{safe_id}.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self, limit: int | None = None) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Could not load session {self.path}: {exc}") from exc
        if not isinstance(data, list):
            raise RuntimeError(f"Session file must contain a JSON list: {self.path}")
        history = [{k: v for k, v in message.items() if k != "timestamp"} for message in data]
        return history[-limit:] if limit else history

    def append(self, messages: list[dict[str, Any]]) -> None:
        history = self.load()
        timestamp = datetime.now(timezone.utc).isoformat()
        history.extend({**message, "timestamp": timestamp} for message in messages)
        temporary = self.path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.path)
