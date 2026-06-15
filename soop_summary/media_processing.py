from __future__ import annotations

import subprocess
from typing import Callable


CommandRunner = Callable[[list[str]], None]


def build_ffmpeg_audio_command(
    input_path: str,
    output_path: str,
    ffmpeg_path: str = "ffmpeg",
) -> list[str]:
    return [
        ffmpeg_path,
        "-y",
        "-i",
        input_path,
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        output_path,
    ]


class FfmpegAudioExtractor:
    def __init__(
        self,
        ffmpeg_path: str = "ffmpeg",
        runner: CommandRunner | None = None,
    ) -> None:
        self._ffmpeg_path = ffmpeg_path
        self._runner = runner or _run_command

    def extract(self, input_path: str, output_path: str) -> str:
        self._runner(
            build_ffmpeg_audio_command(
                input_path=input_path,
                output_path=output_path,
                ffmpeg_path=self._ffmpeg_path,
            )
        )
        return output_path


def _run_command(command: list[str]) -> None:
    subprocess.run(command, check=True)
