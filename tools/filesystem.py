"""Read and write text files inside the configured workspace."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from tools.base import Tool


class WorkspaceTool(Tool):
    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace.expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def resolve(self, path: str) -> Path:
        candidate = (self.workspace / path).resolve()
        if not candidate.is_relative_to(self.workspace):
            raise ValueError("Path must stay inside the MiniOpenClaw workspace.")
        return candidate


class ReadFileTool(WorkspaceTool):
    name = "read_file"
    description = "Read a UTF-8 text file from the workspace."
    parameters = {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path relative to the workspace."}},
        "required": ["path"],
        "additionalProperties": False,
    }

    def execute(self, **arguments: Any) -> str:
        path = self.resolve(str(arguments["path"]))
        if not path.is_file():
            raise FileNotFoundError(f"File not found: {arguments['path']}")
        return path.read_text(encoding="utf-8")[:30000]


class WriteFileTool(WorkspaceTool):
    name = "write_file"
    description = "Create or replace a UTF-8 text file inside the workspace."
    parameters = {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path relative to the workspace."},
            "content": {"type": "string", "description": "Complete text content to write."},
        },
        "required": ["path", "content"],
        "additionalProperties": False,
    }

    def execute(self, **arguments: Any) -> str:
        path = self.resolve(str(arguments["path"]))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(str(arguments["content"]), encoding="utf-8")
        return f"Wrote {path.relative_to(self.workspace)} ({path.stat().st_size} bytes)."
