"""Build the system prompt from workspace identity and memory files."""

from __future__ import annotations

from datetime import datetime, timezone

from agent.memory import MemoryManager


def build_system_prompt(memory: MemoryManager, channel: str | None = None, chat_id: str | None = None) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    parts = [
        "You are MiniOpenClaw, a personal AI assistant.",
        f"Current date and time: {now}",
        f"Workspace: {memory.workspace}",
        "File tools are restricted to the workspace. Use absolute or workspace-relative paths.\n"
        "The shell command tool requires interactive user approval before execution.",
    ]
    if channel:
        parts.append(f"Channel: {channel}")
    if chat_id:
        parts.append(f"Chat ID: {chat_id}")

    sections = ["\n".join(parts)]
    for tag, content in memory.read_all().items():
        sections.append(f"<{tag}>\n{content}\n</{tag}>")
    return "\n\n".join(sections)
