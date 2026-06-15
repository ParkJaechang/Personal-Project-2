from unittest import TestCase

from soop_summary.submissions import SubmitService
from soop_summary.telegram_bot import RecordingTelegramClient, TelegramBotService, TelegramNotifier
from soop_summary.watch_service import MemoryWatchRepository, WatchService


class EmptyStatusProvider:
    def get_status(self, broadcaster_id):
        raise AssertionError("status should not be checked while handling commands")


class TelegramBotServiceTests(TestCase):
    def build_bot(self, allowed_chat_ids=None):
        telegram = RecordingTelegramClient()
        watch_repository = MemoryWatchRepository()
        watch_service = WatchService(
            watch_repository,
            EmptyStatusProvider(),
            TelegramNotifier(telegram),
        )
        bot = TelegramBotService(
            watch_service=watch_service,
            submit_service=SubmitService(),
            telegram=telegram,
            watch_repository=watch_repository,
            allowed_chat_ids=allowed_chat_ids,
        )
        return bot, telegram

    def test_watch_command_registers_session_and_replies(self):
        bot, telegram = self.build_bot()

        bot.handle_text(chat_id=100, text="/watch streamer123")

        self.assertEqual(len(telegram.messages), 1)
        self.assertIn("streamer123", telegram.messages[0].text)
        self.assertIn("watching", telegram.messages[0].text.lower())

    def test_submit_command_queues_job_and_replies(self):
        bot, telegram = self.build_bot()

        bot.handle_text(
            chat_id=100,
            text="/submit https://vod.sooplive.co.kr/player/123",
        )

        self.assertEqual(len(telegram.messages), 1)
        self.assertIn("queued", telegram.messages[0].text.lower())
        self.assertIn("#1", telegram.messages[0].text)

    def test_bare_soop_url_queues_job(self):
        bot, telegram = self.build_bot()

        bot.handle_text(chat_id=100, text="https://vod.sooplive.com/player/123")

        self.assertIn("queued", telegram.messages[0].text.lower())

    def test_status_lists_active_watch_sessions(self):
        bot, telegram = self.build_bot()
        bot.handle_text(chat_id=100, text="/watch streamer123")

        bot.handle_text(chat_id=100, text="/status")

        self.assertIn("streamer123", telegram.messages[-1].text)

    def test_attach_media_command_marks_job_media_ready(self):
        bot, telegram = self.build_bot()
        bot.handle_text(chat_id=100, text="/submit https://vod.sooplive.co.kr/player/123")

        bot.handle_text(chat_id=100, text="/attach_media 1 C:/vods/123.mp4")

        self.assertIn("media_ready", telegram.messages[-1].text)

    def test_unauthorized_chat_is_ignored(self):
        bot, telegram = self.build_bot(allowed_chat_ids={100})

        bot.handle_text(chat_id=999, text="/watch streamer123")

        self.assertEqual(telegram.messages, [])

    def test_attach_media_cannot_update_another_chats_job(self):
        bot, telegram = self.build_bot()
        bot.handle_text(chat_id=100, text="/submit https://vod.sooplive.co.kr/player/123")

        bot.handle_text(chat_id=999, text="/attach_media 1 C:/vods/123.mp4")
        bot.handle_text(chat_id=100, text="/jobs")

        self.assertIn("belongs to another chat", telegram.messages[-2].text)
        self.assertIn("queued", telegram.messages[-1].text)
