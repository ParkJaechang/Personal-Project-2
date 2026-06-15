from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Any, Callable
from urllib import request


@dataclass(frozen=True)
class TimelineItem:
    start_seconds: float
    title: str
    description: str


@dataclass(frozen=True)
class BroadcastSummary:
    title: str
    summary: str
    timeline: list[TimelineItem]


RequestJson = Callable[[str, dict[str, Any]], dict[str, Any]]


class OllamaSummarizer:
    def __init__(
        self,
        model: str,
        endpoint: str = "http://localhost:11434/api/generate",
        request_json: RequestJson | None = None,
    ) -> None:
        self._model = model
        self._endpoint = endpoint
        self._request_json = request_json or _request_json

    def summarize(self, transcript) -> BroadcastSummary:
        response = self._request_json(
            self._endpoint,
            {
                "model": self._model,
                "prompt": _build_prompt(transcript.text),
                "stream": False,
            },
        )
        raw_text = str(response.get("response", "")).strip()
        return _parse_summary(raw_text)


def _build_prompt(transcript_text: str) -> str:
    return (
        "Summarize this Korean livestream transcript as JSON with keys "
        "title, summary, and timeline. timeline must be a list of objects "
        "with start_seconds, title, and description.\n\n"
        f"Transcript:\n{transcript_text}"
    )


def _parse_summary(raw_text: str) -> BroadcastSummary:
    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        return BroadcastSummary(
            title="Broadcast Summary",
            summary=raw_text,
            timeline=[],
        )

    return BroadcastSummary(
        title=str(payload.get("title", "Broadcast Summary")),
        summary=str(payload.get("summary", "")),
        timeline=[
            TimelineItem(
                start_seconds=float(item.get("start_seconds", 0.0)),
                title=str(item.get("title", "")),
                description=str(item.get("description", "")),
            )
            for item in payload.get("timeline", [])
        ],
    )


def _request_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    data = json.dumps(payload).encode("utf-8")
    http_request = request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with request.urlopen(http_request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))
