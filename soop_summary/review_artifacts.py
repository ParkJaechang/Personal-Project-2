from __future__ import annotations

from pathlib import Path

from soop_summary.submissions import Job
from soop_summary.summarization import BroadcastSummary
from soop_summary.transcription import Transcript


class MarkdownReviewWriter:
    def __init__(self, output_dir: Path | str) -> None:
        self._output_dir = Path(output_dir)

    def write(
        self,
        job: Job,
        transcript: Transcript,
        summary: BroadcastSummary,
    ) -> Path:
        self._output_dir.mkdir(parents=True, exist_ok=True)
        path = self._output_dir / f"job-{job.id}-review.md"
        path.write_text(
            _render_markdown(job, transcript, summary),
            encoding="utf-8",
        )
        return path


def _render_markdown(
    job: Job,
    transcript: Transcript,
    summary: BroadcastSummary,
) -> str:
    timeline_lines = [
        f"- {_format_timestamp(item.start_seconds)} {item.title}: {item.description}"
        for item in summary.timeline
    ]
    transcript_lines = [
        f"- {_format_timestamp(segment.start_seconds)}-{_format_timestamp(segment.end_seconds)} {segment.text}"
        for segment in transcript.segments
    ]
    return "\n".join(
        [
            f"# {summary.title}",
            "",
            f"VOD: {job.vod_url}",
            "",
            "## Summary",
            "",
            summary.summary,
            "",
            "## Timeline",
            "",
            *timeline_lines,
            "",
            "## Transcript",
            "",
            *transcript_lines,
            "",
        ]
    )


def _format_timestamp(seconds: float) -> str:
    total_seconds = int(seconds)
    minutes = total_seconds // 60
    remaining_seconds = total_seconds % 60
    return f"{minutes:02d}:{remaining_seconds:02d}"
