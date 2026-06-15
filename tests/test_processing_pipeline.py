from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from soop_summary.job_workflow import JobWorkflow
from soop_summary.processing import JobProcessor
from soop_summary.review_artifacts import MarkdownReviewWriter
from soop_summary.submissions import MemoryJobRepository, SubmitService
from soop_summary.summarization import BroadcastSummary, TimelineItem
from soop_summary.transcription import Transcript, TranscriptSegment


class FakeExtractor:
    def extract(self, input_path, output_path):
        return output_path


class FakeTranscriber:
    def transcribe(self, audio_path):
        return Transcript(
            segments=[
                TranscriptSegment(start_seconds=0.0, end_seconds=5.0, text="hello"),
                TranscriptSegment(start_seconds=5.0, end_seconds=9.5, text="world"),
            ]
        )


class FakeSummarizer:
    def summarize(self, transcript):
        return BroadcastSummary(
            title="Short broadcast",
            summary="A short test broadcast.",
            timeline=[
                TimelineItem(
                    start_seconds=0.0,
                    title="Opening",
                    description="The broadcast starts.",
                )
            ],
        )


class FailingExtractor:
    def extract(self, input_path, output_path):
        raise RuntimeError("ffmpeg failed")


class ProcessingPipelineTests(TestCase):
    def test_process_next_completes_media_ready_job(self):
        with TemporaryDirectory() as directory:
            repository = MemoryJobRepository()
            job = SubmitService(repository=repository).submit(
                chat_id=100,
                vod_url="https://vod.sooplive.co.kr/player/123",
            )
            JobWorkflow(repository).attach_media(job.id, "C:/vods/123.mp4")
            processor = JobProcessor(
                repository=repository,
                audio_extractor=FakeExtractor(),
                transcriber=FakeTranscriber(),
                summarizer=FakeSummarizer(),
                review_writer=MarkdownReviewWriter(Path(directory)),
                audio_dir=Path(directory) / "audio",
            )

            completed = processor.process_next()

            self.assertIsNotNone(completed)
            self.assertEqual(completed.status, "completed")
            self.assertTrue(completed.audio_path.endswith("job-1.wav"))
            self.assertIn(str(Path(directory) / "audio"), completed.audio_path)
            self.assertTrue(completed.summary_path.endswith("job-1-review.md"))
            self.assertIn("Short broadcast", Path(completed.summary_path).read_text(encoding="utf-8"))

    def test_process_next_returns_none_without_media_ready_jobs(self):
        processor = JobProcessor(
            repository=MemoryJobRepository(),
            audio_extractor=FakeExtractor(),
            transcriber=FakeTranscriber(),
            summarizer=FakeSummarizer(),
            review_writer=MarkdownReviewWriter(Path("reviews")),
        )

        self.assertIsNone(processor.process_next())

    def test_process_next_marks_job_failed_on_error(self):
        repository = MemoryJobRepository()
        job = SubmitService(repository=repository).submit(
            chat_id=100,
            vod_url="https://vod.sooplive.co.kr/player/123",
        )
        JobWorkflow(repository).attach_media(job.id, "C:/vods/123.mp4")
        processor = JobProcessor(
            repository=repository,
            audio_extractor=FailingExtractor(),
            transcriber=FakeTranscriber(),
            summarizer=FakeSummarizer(),
            review_writer=MarkdownReviewWriter(Path("reviews")),
        )

        failed = processor.process_next()

        self.assertEqual(failed.status, "failed")
        self.assertEqual(failed.error_message, "ffmpeg failed")
