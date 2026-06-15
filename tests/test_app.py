from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from soop_summary.app import build_components, build_processor, run_loop, run_once
from soop_summary.config import AppConfig
from soop_summary.telegram_bot import RecordingTelegramClient


class SequenceStatusProvider:
    def __init__(self, statuses):
        self.statuses = list(statuses)

    def get_status(self, broadcaster_id):
        return self.statuses.pop(0)


class AppTests(TestCase):
    def test_build_components_wires_persistent_bot_services(self):
        with TemporaryDirectory() as directory:
            config = AppConfig(
                telegram_bot_token="token",
                allowed_chat_ids={100},
                state_dir=Path(directory),
                poll_timeout_seconds=1,
            )
            telegram = RecordingTelegramClient()
            components = build_components(
                config,
                telegram=telegram,
                status_provider=SequenceStatusProvider(["live", "offline"]),
            )

            components.bot.handle_text(100, "/watch streamer123")
            components.watch_service.poll_once()
            components.watch_service.poll_once()

            self.assertIn("streamer123", telegram.messages[-1].text)
            self.assertIn("ended", telegram.messages[-1].text)

    def test_run_once_polls_telegram_then_watch_status(self):
        with TemporaryDirectory() as directory:
            config = AppConfig(
                telegram_bot_token="token",
                allowed_chat_ids=None,
                state_dir=Path(directory),
                poll_timeout_seconds=1,
            )
            telegram = RecordingTelegramClient()
            components = build_components(
                config,
                telegram=telegram,
                status_provider=SequenceStatusProvider(["offline"]),
            )

            run_once(components)

            self.assertEqual(telegram.messages, [])

    def test_run_loop_repeats_ticks_and_sleeps_between_them(self):
        with TemporaryDirectory() as directory:
            config = AppConfig(
                telegram_bot_token="token",
                allowed_chat_ids=None,
                state_dir=Path(directory),
                poll_timeout_seconds=1,
            )
            telegram = RecordingTelegramClient()
            components = build_components(
                config,
                telegram=telegram,
                status_provider=SequenceStatusProvider(["offline", "offline"]),
            )
            sleeps = []

            run_loop(
                components,
                interval_seconds=5,
                sleep=sleeps.append,
                max_iterations=2,
            )

            self.assertEqual(sleeps, [5, 5])

    def test_build_processor_returns_none_when_no_jobs_are_ready(self):
        with TemporaryDirectory() as directory:
            config = AppConfig(
                telegram_bot_token="token",
                allowed_chat_ids=None,
                state_dir=Path(directory),
                poll_timeout_seconds=1,
            )
            processor = build_processor(config)

            self.assertIsNone(processor.process_next())
