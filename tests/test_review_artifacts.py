from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from soop_summary.review_artifacts import MarkdownReviewWriter
from soop_summary.submissions import Job
from soop_summary.summarization import BroadcastSummary, TimelineItem
from soop_summary.transcription import Transcript, TranscriptSegment


class ReviewArtifactTests(TestCase):
    def test_markdown_writer_creates_review_file(self):
        with TemporaryDirectory() as directory:
            writer = MarkdownReviewWriter(Path(directory))
            path = writer.write(
                job=Job(
                    id=1,
                    chat_id=100,
                    vod_url="https://vod.sooplive.co.kr/player/123",
                    status="processing",
                ),
                transcript=Transcript(
                    segments=[
                        TranscriptSegment(start_seconds=0.0, end_seconds=3.0, text="hello"),
                    ]
                ),
                summary=BroadcastSummary(
                    title="Broadcast title",
                    summary="Short summary.",
                    timeline=[
                        TimelineItem(
                            start_seconds=0.0,
                            title="Start",
                            description="Opening moment.",
                        )
                    ],
                ),
            )

            content = path.read_text(encoding="utf-8")
            self.assertIn("# Broadcast title", content)
            self.assertIn("00:00 Start", content)
            self.assertIn("hello", content)
