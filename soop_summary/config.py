from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class AppConfig:
    telegram_bot_token: str
    allowed_chat_ids: set[int] | None
    state_dir: Path
    poll_timeout_seconds: int
    loop_interval_seconds: int = 30
    soop_status_min_interval_seconds: int = 60
    ffmpeg_path: str = "ffmpeg"
    whisper_model: str = "small"
    ollama_model: str = "qwen2.5:7b"
    ollama_endpoint: str = "http://localhost:11434/api/generate"

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "AppConfig":
        values = env or os.environ
        token = values.get("TELEGRAM_BOT_TOKEN", "").strip()
        if not token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required.")

        return cls(
            telegram_bot_token=token,
            allowed_chat_ids=_parse_allowed_chat_ids(
                values.get("TELEGRAM_ALLOWED_CHAT_ID", ""),
            ),
            state_dir=Path(values.get("STATE_DIR", "state")),
            poll_timeout_seconds=int(values.get("POLL_TIMEOUT_SECONDS", "30")),
            loop_interval_seconds=int(values.get("LOOP_INTERVAL_SECONDS", "30")),
            soop_status_min_interval_seconds=int(
                values.get("SOOP_STATUS_MIN_INTERVAL_SECONDS", "60"),
            ),
            ffmpeg_path=values.get("FFMPEG_PATH", "ffmpeg"),
            whisper_model=values.get("WHISPER_MODEL", "small"),
            ollama_model=values.get("OLLAMA_MODEL", "qwen2.5:7b"),
            ollama_endpoint=values.get(
                "OLLAMA_ENDPOINT",
                "http://localhost:11434/api/generate",
            ),
        )


def _parse_allowed_chat_ids(raw: str) -> set[int] | None:
    parts = [part.strip() for part in raw.split(",") if part.strip()]
    if not parts:
        return None
    return {int(part) for part in parts}
