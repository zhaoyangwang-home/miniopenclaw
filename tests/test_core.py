import tempfile
import unittest
from pathlib import Path

from agent.memory import MemoryManager
from cron.service import CronService
from session.manager import SessionManager


class CoreTests(unittest.TestCase):
    def test_memory_seeds_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            memory = MemoryManager(Path(directory))
            files = memory.read_all()
            self.assertIn("soul", files)
            self.assertIn("bootstrap", files)
            self.assertIn("heartbeat", files)

    def test_session_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            session = SessionManager("test:123", Path(directory))
            session.append([{"role": "user", "content": "hello"}])
            loaded = session.load(limit=1)
            self.assertEqual(loaded[-1]["content"], "hello")

    def test_cron_add_list_remove(self):
        with tempfile.TemporaryDirectory() as directory:
            import asyncio
            queue = asyncio.Queue()
            cron = CronService(queue, Path(directory) / "cron.json")
            job = cron.add("in:5m", "check status", "telegram", "123")
            self.assertEqual(len(cron.list_jobs()), 1)
            self.assertTrue(cron.remove(job.id))


if __name__ == "__main__":
    unittest.main()
