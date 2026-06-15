from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Protocol

from soop_summary.submissions import Job, JobRepository
from soop_summary.summarization import BroadcastSummary
from soop_summary.transcription import Transcript


class AudioExtractor(Protocol):
    def extract(self, input_path: str, output_path: str) -> str:
        raise NotImplementedError


class Transcriber(Protocol):
    def transcribe(self, audio_path: str) -> Transcript:
        raise NotImplementedError


class Summarizer(Protocol):
    def summarize(self, transcript: Transcript) -> BroadcastSummary:
        raise NotImplementedError


class ReviewWriter(Protocol):
    def write(
        self,
        job: Job,
        transcript: Transcript,
        summary: BroadcastSummary,
    ) -> Path:
        raise NotImplementedError


class JobProcessor:
    def __init__(
        self,
        repository: JobRepository,
        audio_extractor: AudioExtractor,
        transcriber: Transcriber,
        summarizer: Summarizer,
        review_writer: ReviewWriter,
        audio_dir: Path | str = Path("state") / "audio",
    ) -> None:
        self._repository = repository
        self._audio_extractor = audio_extractor
        self._transcriber = transcriber
        self._summarizer = summarizer
        self._review_writer = review_writer
        self._audio_dir = Path(audio_dir)

    def process_next(self) -> Job | None:
        job = self._next_media_ready_job()
        if job is None:
            return None

        if job.media_path is None:
            return self._fail(job, "media_path is missing")

        try:
            audio_path = self._audio_extractor.extract(
                input_path=job.media_path,
                output_path=str(self._audio_dir / f"job-{job.id}.wav"),
            )
            transcript = self._transcriber.transcribe(audio_path)
            summary = self._summarizer.summarize(transcript)
            review_path = self._review_writer.write(job, transcript, summary)
            return self._repository.update(
                replace(
                    job,
                    status="completed",
                    audio_path=audio_path,
                    summary_path=str(review_path),
                    error_message=None,
                )
            )
        except Exception as exc:
            return self._fail(job, str(exc))

    def _next_media_ready_job(self) -> Job | None:
        for job in self._repository.list_all():
            if job.status == "media_ready":
                return job
        return None

    def _fail(self, job: Job, message: str) -> Job:
        return self._repository.update(
            replace(
                job,
                status="failed",
                error_message=message,
            )
        )
