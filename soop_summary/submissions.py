from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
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
    media_path: str | None = None
    audio_path: str | None = None
    transcript_path: str | None = None
    summary_path: str | None = None
    error_message: str | None = None


class JobRepository(Protocol):
    def add(self, chat_id: int, vod_url: str) -> Job:
        raise NotImplementedError

    def update(self, job: Job) -> Job:
        raise NotImplementedError

    def list_all(self) -> list[Job]:
        raise NotImplementedError


class MemoryJobRepository:
    def __init__(self) -> None:
        self._next_id = 1
        self._jobs: list[Job] = []

    def add(self, chat_id: int, vod_url: str) -> Job:
        job = Job(
            id=self._next_id,
            chat_id=chat_id,
            vod_url=vod_url,
            status="queued",
        )
        self._next_id += 1
        self._jobs.append(job)
        return job

    def list_all(self) -> list[Job]:
        return list(self._jobs)

    def update(self, job: Job) -> Job:
        for index, stored in enumerate(self._jobs):
            if stored.id == job.id:
                self._jobs[index] = job
                return job
        raise ValueError(f"Job #{job.id} was not found.")


class SubmitService:
    def __init__(self, repository: JobRepository | None = None) -> None:
        self._repository = repository or MemoryJobRepository()

    def submit(self, chat_id: int, vod_url: str) -> Job:
        if not _is_allowed_soop_url(vod_url):
            raise ValueError("Only SOOP or legacy AfreecaTV VOD links are supported.")

        return self._repository.add(chat_id=chat_id, vod_url=vod_url)

    def list_jobs(self) -> list[Job]:
        return self._repository.list_all()

    @property
    def repository(self) -> JobRepository:
        return self._repository


def _is_allowed_soop_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    return parsed.scheme in {"http", "https"} and any(
        host == suffix or host.endswith(f".{suffix}") for suffix in ALLOWED_HOST_SUFFIXES
    )
