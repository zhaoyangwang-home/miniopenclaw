
"""CLI entry point for MiniOpenClaw."""

from __future__ import annotations

import asyncio
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from agent.loop import run_agent
from session.manager import SessionManager
from tools.exec import ExecTool
from tools.filesystem import ReadFileTool, WriteFileTool

MODEL = os.environ.get("MINIOPENCLAW_MODEL", "openrouter/anthropic/claude-sonnet-4-5")
WORKSPACE = Path(os.environ.get("MINIOPENCLAW_WORKSPACE", "~/.miniopenclaw/workspace")).expanduser()


def build_system_prompt() -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return (
        "You are MiniOpenClaw, a personal AI assistant.\n"
        f"Current date and time: {now}\n"
        f"Workspace: {WORKSPACE.resolve()}\n"
        "Use the provided tools when useful. File tools are restricted to the workspace. "
        "The user must approve every shell command before it runs. Be clear about actions and errors."
    )


async def handle_message(user_message: str, session: SessionManager, history: list[dict]) -> str:
    tools = [ReadFileTool(WORKSPACE), WriteFileTool(WORKSPACE), ExecTool(WORKSPACE)]
    reply, new_messages = await run_agent(
        user_message,
        tools,
        history=history,
        system_prompt=build_system_prompt(),
        model=MODEL,
    )
    session.append(new_messages)
    return reply


async def main() -> None:
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("Set OPENROUTER_API_KEY to your OpenRouter API key, then run again.")

    session = SessionManager("cli-default")
    history = session.load()
    if len(sys.argv) > 1:
        print(await handle_message(" ".join(sys.argv[1:]), session, history))
        return

    print("MiniOpenClaw is ready. Type /exit to quit.")
    while True:
        try:
            user_message = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if user_message.lower() in {"/exit", "/quit"}:
            return
        if not user_message:
            continue
        try:
            print(f"\nMiniOpenClaw: {await handle_message(user_message, session, history)}")
            history = session.load()
        except Exception as exc:
            print(f"\nMiniOpenClaw error: {exc}", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
