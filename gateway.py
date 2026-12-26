"""Persistent Telegram gateway with heartbeat and cron scheduling."""

from __future__ import annotations

import asyncio
import os
import signal
from datetime import datetime, time
from pathlib import Path

from agent.context import build_system_prompt
from agent.loop import run_agent
from agent.memory import MemoryManager
from channels.telegram import TelegramAdapter
from config.schema import AppConfig, load_config
from cron.service import CronService
from session.manager import SessionManager
from tools.cron import CronAddTool, CronListTool, CronRemoveTool
from tools.exec import ExecTool
from tools.filesystem import ReadFileTool, WriteFileTool

MODEL = os.environ.get("MINIOPENCLAW_MODEL", "openrouter/anthropic/claude-sonnet-4-5")


def _parse_interval(interval: str) -> int:
    unit_map = {"s": 1, "m": 60, "h": 3600}
    if len(interval) < 2 or interval[-1] not in unit_map:
        raise ValueError("Heartbeat interval must end in s, m, or h, for example 30m")
    value = int(interval[:-1])
    if value <= 0:
        raise ValueError("Heartbeat interval must be greater than zero")
    return value * unit_map[interval[-1]]


async def _message_loop(queue: asyncio.Queue, adapter: TelegramAdapter, tools: list, memory: MemoryManager) -> None:
    sessions: dict[str, list] = {}
    while True:
        message = await queue.get()
        chat_id = str(message["chat_id"])
        channel = str(message.get("channel", "telegram"))
        sender_id = str(message.get("sender_id", ""))
        text = str(message["text"])

        session = SessionManager(f"{channel}:{chat_id}")
        if chat_id not in sessions:
            sessions[chat_id] = session.load(limit=50)
        history = sessions[chat_id]

        system_prompt = build_system_prompt(memory, channel=channel, chat_id=chat_id)
        if sender_id in {"heartbeat", "cron"}:
            text = f"[Automated {sender_id} — act on these instructions, do not describe them]\n\n{text}"

        try:
            response, new_messages = await run_agent(
                text,
                tools,
                history=history,
                system_prompt=system_prompt,
                model=MODEL,
            )
        except Exception as exc:
            response = f"MiniOpenClaw error: {exc}"
            new_messages = []

        if new_messages:
            session.append(new_messages)
            history.extend(new_messages)

        if sender_id in {"heartbeat", "cron"} and response.strip().startswith("HEARTBEAT_OK"):
            continue
        await adapter.send(chat_id, response)


async def _heartbeat_loop(queue: asyncio.Queue, memory: MemoryManager, config: AppConfig) -> None:
    heartbeat = config.heartbeat
    if not heartbeat.enabled or not heartbeat.chat_id:
        return
    interval = _parse_interval(heartbeat.interval)
    while True:
        await asyncio.sleep(interval)
        now = datetime.now().time()
        start = time.fromisoformat(heartbeat.active_hours_start)
        end = time.fromisoformat(heartbeat.active_hours_end)
        if not start <= now <= end:
            continue
        heartbeat_path = Path(memory.workspace) / "HEARTBEAT.md"
        if not heartbeat_path.exists():
            continue
        text = heartbeat_path.read_text(encoding="utf-8").strip()
        if text:
            await queue.put({
                "channel": heartbeat.channel,
                "chat_id": heartbeat.chat_id,
                "sender_id": "heartbeat",
                "text": text,
            })


async def main() -> None:
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("Set OPENROUTER_API_KEY to your OpenRouter API key, then run again.")

    config = load_config()
    memory = MemoryManager()
    inbound: asyncio.Queue = asyncio.Queue()
    cron = CronService(inbound)
    tools = [
        ReadFileTool(memory.workspace),
        WriteFileTool(memory.workspace),
        ExecTool(memory.workspace),
        CronAddTool(cron),
        CronListTool(cron),
        CronRemoveTool(cron),
    ]

    adapter = TelegramAdapter(config.telegram.bot_token, config.telegram.allow_from, inbound)
    await adapter.start()
    print("Gateway running. Press Ctrl+C to stop.")

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    tasks = [
        asyncio.create_task(_message_loop(inbound, adapter, tools, memory)),
        asyncio.create_task(_heartbeat_loop(inbound, memory, config)),
        asyncio.create_task(cron.run()),
    ]

    await stop_event.wait()
    print("\nShutting down...")
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    await adapter.stop()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
