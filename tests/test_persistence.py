from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase

from soop_summary.persistence import JsonJobRepository, JsonWatchRepository
from soop_summary.submissions import SubmitService
from soop_summary.watch_service import LIVE, WatchSession


class PersistenceTests(TestCase):
    def test_json_watch_repository_restores_sessions(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "watches.json"
            repository = JsonWatchRepository(path)
            repository.save(WatchSession(chat_id=100, broadcaster_id="streamer123", state=LIVE))

            restored = JsonWatchRepository(path)

            self.assertEqual(
                restored.list_active(),
                [WatchSession(chat_id=100, broadcaster_id="streamer123", state=LIVE)],
            )

    def test_json_job_repository_restores_next_id(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "jobs.json"
            service = SubmitService(repository=JsonJobRepository(path))
            first = service.submit(100, "https://vod.sooplive.co.kr/player/123")

            restored_service = SubmitService(repository=JsonJobRepository(path))
            second = restored_service.submit(100, "https://vod.sooplive.co.kr/player/456")

            self.assertEqual(first.id, 1)
            self.assertEqual(second.id, 2)
