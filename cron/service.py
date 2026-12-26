"""Persistent one-shot, interval, and cron-expression scheduling."""

from __future__ import annotations

import asyncio
import json
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

CRON_PATH = Path.home() / ".miniopenclaw" / "cron.json"


@dataclass
class CronJob:
    id: str
    schedule: str
    message: str
    channel: str
    chat_id: str
    enabled: bool = True
    next_run: str | None = None


def _next_run(schedule: str, now: datetime) -> datetime:
    unit_map = {"s": 1, "m": 60, "h": 3600}
    if schedule.startswith("in:"):
        spec = schedule[3:].strip()
        return datetime.fromtimestamp(now.timestamp() + int(spec[:-1]) * unit_map[spec[-1]], tz=timezone.utc)
    if schedule.startswith("interval:"):
        seconds = int(schedule.split(":", 1)[1])
        return datetime.fromtimestamp(now.timestamp() + seconds, tz=timezone.utc)
    from croniter import croniter
    return croniter(schedule, now).get_next(datetime).replace(tzinfo=timezone.utc)


class CronService:
    def __init__(self, queue: asyncio.Queue, path: Path = CRON_PATH) -> None:
        self._queue = queue
        self._path = path
        self._jobs: list[CronJob] = []
        self._load()

    def _load(self) -> None:
        if not self._path.exists():
            return
        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Could not load cron jobs {self._path}: {exc}") from exc
        now = datetime.now(timezone.utc)
        for item in data:
            job = CronJob(**item)
            if job.enabled:
                try:
                    job.next_run = job.next_run or _next_run(job.schedule, now).isoformat()
                except Exception:
                    job.enabled = False
            self._jobs.append(job)

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(".tmp")
        temporary.write_text(json.dumps([asdict(job) for job in self._jobs], indent=2), encoding="utf-8")
        temporary.replace(self._path)

    def add(self, schedule: str, message: str, channel: str, chat_id: str) -> CronJob:
        next_run = _next_run(schedule, datetime.now(timezone.utc))
        job = CronJob(str(uuid.uuid4()), schedule, message, channel, chat_id, True, next_run.isoformat())
        self._jobs.append(job)
        self._save()
        return job

    def remove(self, job_id: str) -> bool:
        before = len(self._jobs)
        self._jobs = [job for job in self._jobs if job.id != job_id]
        if len(self._jobs) < before:
            self._save()
            return True
        return False

    def list_jobs(self) -> list[CronJob]:
        return list(self._jobs)

    async def run(self) -> None:
        while True:
            now = datetime.now(timezone.utc)
            for job in self._jobs:
                if not job.enabled or not job.next_run:
                    continue
                next_run = datetime.fromisoformat(job.next_run)
                if next_run.tzinfo is None:
                    next_run = next_run.replace(tzinfo=timezone.utc)
                if next_run <= now:
                    await self._queue.put({
                        "channel": job.channel,
                        "chat_id": job.chat_id,
                        "sender_id": "cron",
                        "text": job.message,
                    })
                    if job.schedule.startswith("in:"):
                        job.enabled = False
                    else:
                        job.next_run = _next_run(job.schedule, now).isoformat()
                    self._save()
            await asyncio.sleep(10)
