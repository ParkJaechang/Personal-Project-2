from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class TranscriptSegment:
    start_seconds: float
    end_seconds: float
    text: str


@dataclass(frozen=True)
class Transcript:
    segments: list[TranscriptSegment]

    @property
    def text(self) -> str:
        return "\n".join(segment.text for segment in self.segments)


ModelFactory = Callable[[str], object]


class FasterWhisperTranscriber:
    def __init__(
        self,
        model_name: str = "small",
        model_factory: ModelFactory | None = None,
    ) -> None:
        self._model_name = model_name
        self._model_factory = model_factory or _load_faster_whisper_model
        self._model = None

    def transcribe(self, audio_path: str) -> Transcript:
        model = self._get_model()
        segments, _info = model.transcribe(audio_path)
        return Transcript(
            segments=[
                TranscriptSegment(
                    start_seconds=float(segment.start),
                    end_seconds=float(segment.end),
                    text=str(segment.text).strip(),
                )
                for segment in segments
            ]
        )

    def _get_model(self):
        if self._model is None:
            self._model = self._model_factory(self._model_name)
        return self._model


def _load_faster_whisper_model(model_name: str):
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "faster-whisper is not installed. Install it before using FasterWhisperTranscriber."
        ) from exc
    return WhisperModel(model_name)
