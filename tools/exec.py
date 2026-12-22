"""Run a shell command in the workspace after asking the user."""

from __future__ import annotations

import shlex
import subprocess
from pathlib import Path
from typing import Any

from tools.base import Tool


class ExecTool(Tool):
    name = "run_command"
    description = "Run a shell command in the workspace. The user must approve each command."
    parameters = {
        "type": "object",
        "properties": {"command": {"type": "string", "description": "Command to run."}},
        "required": ["command"],
        "additionalProperties": False,
    }

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace.expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def execute(self, **arguments: Any) -> str:
        command = str(arguments["command"]).strip()
        if not command:
            raise ValueError("Command cannot be empty.")
        print(f"\nMiniOpenClaw requests permission to run:\n  {command}")
        if not __import__("sys").stdin.isatty():
            return "Command blocked: confirmation requires an interactive terminal."
        answer = input("Run this command? [y/N] ").strip().lower()
        if answer not in {"y", "yes"}:
            return "Command cancelled by user."
        completed = subprocess.run(
            command,
            shell=True,
            cwd=self.workspace,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        output = (completed.stdout + completed.stderr).strip()
        return f"Exit code: {completed.returncode}\n{output[:12000]}".strip()
