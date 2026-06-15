from unittest import TestCase

from soop_summary.config import AppConfig


class ConfigTests(TestCase):
    def test_config_reads_required_telegram_token(self):
        config = AppConfig.from_env(
            {
                "TELEGRAM_BOT_TOKEN": "token",
                "TELEGRAM_ALLOWED_CHAT_ID": "100",
                "STATE_DIR": "state",
                "POLL_TIMEOUT_SECONDS": "12",
            }
        )

        self.assertEqual(config.telegram_bot_token, "token")
        self.assertEqual(config.allowed_chat_ids, {100})
        self.assertEqual(str(config.state_dir), "state")
        self.assertEqual(config.poll_timeout_seconds, 12)

    def test_missing_token_is_rejected(self):
        with self.assertRaises(ValueError):
            AppConfig.from_env({})
