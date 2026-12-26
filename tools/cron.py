"""Model-callable tools for managing scheduled jobs."""

from __future__ import annotations

from typing import Any

from cron.service import CronService
from tools.base import Tool


class CronAddTool(Tool):
    name = "cron_add"
    description = "Schedule a future message. Use in:5m, interval:3600, or a cron expression."
    parameters = {
        "type": "object",
        "properties": {
            "schedule": {"type": "string", "description": "Examples: in:5m, interval:3600, 0 9 * * *"},
            "message": {"type": "string", "description": "Message or instruction to inject when due."},
            "channel": {"type": "string", "description": "Delivery channel, usually telegram."},
            "chat_id": {"type": "string", "description": "Destination chat ID."},
        },
        "required": ["schedule", "message", "channel", "chat_id"],
        "additionalProperties": False,
    }

    def __init__(self, cron: CronService) -> None:
        self._cron = cron

    def execute(self, **arguments: Any) -> str:
        job = self._cron.add(arguments["schedule"], arguments["message"], arguments["channel"], arguments["chat_id"])
        return f"Scheduled job {job.id}: {job.message!r} (next run: {job.next_run})"


class CronListTool(Tool):
    name = "cron_list"
    description = "List all scheduled cron jobs."
    parameters = {"type": "object", "properties": {}, "required": [], "additionalProperties": False}

    def __init__(self, cron: CronService) -> None:
        self._cron = cron

    def execute(self, **arguments: Any) -> str:
        jobs = self._cron.list_jobs()
        if not jobs:
            return "No jobs scheduled."
        return "\n".join(
            f"[{job.id[:8]}] {job.schedule!r} -> {job.message!r} ({'enabled' if job.enabled else 'disabled'}, next: {job.next_run})"
            for job in jobs
        )


class CronRemoveTool(Tool):
    name = "cron_remove"
    description = "Remove a scheduled cron job by ID or short ID prefix."
    parameters = {
        "type": "object",
        "properties": {"job_id": {"type": "string", "description": "Full ID or first 8 characters."}},
        "required": ["job_id"],
        "additionalProperties": False,
    }

    def __init__(self, cron: CronService) -> None:
        self._cron = cron

    def execute(self, **arguments: Any) -> str:
        job_id = str(arguments["job_id"])
        if len(job_id) < 36:
            match = next((job.id for job in self._cron.list_jobs() if job.id.startswith(job_id)), None)
            if match:
                job_id = match
        removed = self._cron.remove(job_id)
        return f"Removed job {job_id}." if removed else f"No job found with ID {job_id}."
