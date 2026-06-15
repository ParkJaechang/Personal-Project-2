from unittest import TestCase

from soop_summary.telegram_commands import parse_command


class TelegramCommandTests(TestCase):
    def test_watch_command_extracts_broadcaster_id(self):
        command = parse_command("/watch streamer123")

        self.assertEqual(command.name, "watch")
        self.assertEqual(command.args, ["streamer123"])

    def test_bare_soop_url_is_submit_command(self):
        command = parse_command("https://vod.sooplive.co.kr/player/123")

        self.assertEqual(command.name, "submit")
        self.assertEqual(command.args, ["https://vod.sooplive.co.kr/player/123"])
