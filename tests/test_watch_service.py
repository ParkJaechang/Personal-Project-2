from unittest import TestCase

from soop_summary.watch_service import MemoryWatchRepository, RecordingNotifier, WatchService


class FakeStatusProvider:
    def __init__(self, statuses):
        self.statuses = list(statuses)

    def get_status(self, broadcaster_id):
        return self.statuses.pop(0)


class WatchServiceTests(TestCase):
    def test_watch_registers_waiting_session(self):
        service = WatchService(MemoryWatchRepository(), FakeStatusProvider([]), RecordingNotifier())

        session = service.watch(chat_id=100, broadcaster_id="streamer123")

        self.assertEqual(session.state, "waiting_for_live")

    def test_notifies_after_live_to_offline_transition(self):
        notifier = RecordingNotifier()
        service = WatchService(
            MemoryWatchRepository(),
            FakeStatusProvider(["live", "offline"]),
            notifier,
        )
        service.watch(chat_id=100, broadcaster_id="streamer123")

        service.poll_once()
        service.poll_once()

        self.assertEqual(len(notifier.messages), 1)
        self.assertIn("streamer123", notifier.messages[0].text)

    def test_initial_offline_does_not_notify(self):
        notifier = RecordingNotifier()
        service = WatchService(
            MemoryWatchRepository(),
            FakeStatusProvider(["offline"]),
            notifier,
        )
        service.watch(chat_id=100, broadcaster_id="streamer123")

        service.poll_once()

        self.assertEqual(notifier.messages, [])
