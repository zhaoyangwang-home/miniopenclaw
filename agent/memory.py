"""Workspace-backed personality and persistent memory."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


class MemoryManager:
    def __init__(self, workspace: Path | None = None) -> None:
        default = Path(os.environ.get("MINIOPENCLAW_WORKSPACE", "~/.miniopenclaw/workspace")).expanduser()
        self.workspace = (workspace or default).expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        self._seed_templates()

    def _seed_templates(self) -> None:
        templates_dir = Path(__file__).resolve().parent.parent / "workspace-templates"
        if not templates_dir.is_dir():
            return
        is_fresh = not (self.workspace / "SOUL.md").exists()
        for template in templates_dir.iterdir():
            if template.name == "BOOTSTRAP.md" and not is_fresh:
                continue
            destination = self.workspace / template.name
            if not destination.exists():
                shutil.copy2(template, destination)

    def read_all(self) -> dict[str, str]:
        result: dict[str, str] = {}
        for filename in ("AGENTS.md", "BOOTSTRAP.md", "MEMORY.md", "SOUL.md", "USER.md", "HEARTBEAT.md"):
            path = self.workspace / filename
            try:
                content = path.read_text(encoding="utf-8").strip()
            except (FileNotFoundError, OSError):
                continue
            if content:
                result[Path(filename).stem.lower()] = content
        return result
