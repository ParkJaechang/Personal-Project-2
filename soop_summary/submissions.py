from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse


ALLOWED_HOST_SUFFIXES = (
    "sooplive.co.kr",
    "sooplive.com",
    "afreecatv.com",
)


@dataclass(frozen=True)
class Job:
    id: int
    chat_id: int
    vod_url: str
    status: str


class SubmitService:
    def __init__(self) -> None:
        self._next_id = 1
        self.jobs: list[Job] = []

    def submit(self, chat_id: int, vod_url: str) -> Job:
        if not _is_allowed_soop_url(vod_url):
            raise ValueError("Only SOOP or legacy AfreecaTV VOD links are supported.")

        job = Job(
            id=self._next_id,
            chat_id=chat_id,
            vod_url=vod_url,
            status="queued",
        )
        self._next_id += 1
        self.jobs.append(job)
        return job


def _is_allowed_soop_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    return parsed.scheme in {"http", "https"} and any(
        host == suffix or host.endswith(f".{suffix}") for suffix in ALLOWED_HOST_SUFFIXES
    )
