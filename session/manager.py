"""Small JSON-backed conversation session store."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


class SessionManager:
    def __init__(self, session_id: str, directory: Path | None = None) -> None:
        safe_id = re.sub(r"[^A-Za-z0-9_.-]", "_", session_id)
        self.path = (directory or Path.home() / ".miniopenclaw" / "sessions") / f"{safe_id}.json"

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Could not load session {self.path}: {exc}") from exc
        if not isinstance(data, list):
            raise RuntimeError(f"Session file must contain a JSON list: {self.path}")
        return data

    def append(self, messages: list[dict[str, Any]]) -> None:
        history = self.load()
        history.extend(messages)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(history, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.path)
