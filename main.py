"""CLI entry point for MiniOpenClaw."""

from __future__ import annotations

import asyncio
import os
import sys

from agent.context import build_system_prompt
from agent.loop import run_agent
from agent.memory import MemoryManager
from session.manager import SessionManager
from tools.exec import ExecTool
from tools.filesystem import ReadFileTool, WriteFileTool

MODEL = os.environ.get("MINIOPENCLAW_MODEL", "openrouter/anthropic/claude-sonnet-4-5")


async def handle_message(user_message: str, session: SessionManager, history: list[dict], memory: MemoryManager) -> str:
    tools = [ReadFileTool(memory.workspace), WriteFileTool(memory.workspace), ExecTool(memory.workspace)]
    reply, new_messages = await run_agent(
        user_message,
        tools,
        history=history,
        system_prompt=build_system_prompt(memory),
        model=MODEL,
    )
    session.append(new_messages)
    return reply


async def main() -> None:
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("Set OPENROUTER_API_KEY to your OpenRouter API key, then run again.")

    memory = MemoryManager()
    session = SessionManager("cli-default")
    history = session.load(limit=50)
    if len(sys.argv) > 1:
        print(await handle_message(" ".join(sys.argv[1:]), session, history, memory))
        return

    print("MiniOpenClaw is ready. Type /help for commands or /exit to quit.")
    print(f"Workspace: {memory.workspace}")
    print(f"Model: {MODEL}")
    while True:
        try:
            user_message = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if user_message.lower() in {"/exit", "/quit"}:
            return
        if user_message.lower() == "/help":
            print("Commands: /help, /exit, /quit")
            continue
        if not user_message:
            continue
        try:
            print(f"\nMiniOpenClaw: {await handle_message(user_message, session, history, memory)}")
            history = session.load(limit=50)
        except Exception as exc:
            print(f"\nMiniOpenClaw error: {exc}", file=sys.stderr)


if __name__ == "__main__":
    asyncio.run(main())
