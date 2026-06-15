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
                "LOOP_INTERVAL_SECONDS": "7",
                "SOOP_STATUS_MIN_INTERVAL_SECONDS": "60",
                "FFMPEG_PATH": "custom-ffmpeg",
                "WHISPER_MODEL": "medium",
                "OLLAMA_MODEL": "qwen",
                "OLLAMA_ENDPOINT": "http://ollama.test/api/generate",
            }
        )

        self.assertEqual(config.telegram_bot_token, "token")
        self.assertEqual(config.allowed_chat_ids, {100})
        self.assertEqual(str(config.state_dir), "state")
        self.assertEqual(config.poll_timeout_seconds, 12)
        self.assertEqual(config.loop_interval_seconds, 7)
        self.assertEqual(config.soop_status_min_interval_seconds, 60)
        self.assertEqual(config.ffmpeg_path, "custom-ffmpeg")
        self.assertEqual(config.whisper_model, "medium")
        self.assertEqual(config.ollama_model, "qwen")
        self.assertEqual(config.ollama_endpoint, "http://ollama.test/api/generate")

    def test_missing_token_is_rejected(self):
        with self.assertRaises(ValueError):
            AppConfig.from_env({})
