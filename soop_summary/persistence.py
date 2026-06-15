from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from soop_summary.submissions import Job
from soop_summary.watch_service import LIVE, WAITING_FOR_LIVE, WatchSession


class JsonWatchRepository:
    def __init__(self, path: Path | str) -> None:
        self._path = Path(path)

    def save(self, session: WatchSession) -> WatchSession:
        sessions = {
            (stored.chat_id, stored.broadcaster_id): stored
            for stored in self.list_all()
        }
        sessions[(session.chat_id, session.broadcaster_id)] = session
        self._write([_session_to_dict(item) for item in sessions.values()])
        return session

    def list_active(self) -> list[WatchSession]:
        return [
            session
            for session in self.list_all()
            if session.state in {WAITING_FOR_LIVE, LIVE}
        ]

    def list_all(self) -> list[WatchSession]:
        return [_session_from_dict(item) for item in self._read()]

    def _read(self) -> list[dict[str, Any]]:
        if not self._path.exists():
            return []
        with self._path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _write(self, sessions: list[dict[str, Any]]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("w", encoding="utf-8") as handle:
            json.dump(sessions, handle, ensure_ascii=False, indent=2)


class JsonJobRepository:
    def __init__(self, path: Path | str) -> None:
        self._path = Path(path)

    def add(self, chat_id: int, vod_url: str) -> Job:
        jobs = self.list_all()
        next_id = max((job.id for job in jobs), default=0) + 1
        job = Job(
            id=next_id,
            chat_id=chat_id,
            vod_url=vod_url,
            status="queued",
        )
        jobs.append(job)
        self._write([_job_to_dict(item) for item in jobs])
        return job

    def list_all(self) -> list[Job]:
        return [_job_from_dict(item) for item in self._read()]

    def update(self, job: Job) -> Job:
        jobs = self.list_all()
        for index, stored in enumerate(jobs):
            if stored.id == job.id:
                jobs[index] = job
                self._write([_job_to_dict(item) for item in jobs])
                return job
        raise ValueError(f"Job #{job.id} was not found.")

    def _read(self) -> list[dict[str, Any]]:
        if not self._path.exists():
            return []
        with self._path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _write(self, jobs: list[dict[str, Any]]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("w", encoding="utf-8") as handle:
            json.dump(jobs, handle, ensure_ascii=False, indent=2)


def _session_to_dict(session: WatchSession) -> dict[str, Any]:
    return {
        "chat_id": session.chat_id,
        "broadcaster_id": session.broadcaster_id,
        "state": session.state,
    }


def _session_from_dict(item: dict[str, Any]) -> WatchSession:
    return WatchSession(
        chat_id=int(item["chat_id"]),
        broadcaster_id=str(item["broadcaster_id"]),
        state=str(item["state"]),
    )


def _job_to_dict(job: Job) -> dict[str, Any]:
    return {
        "id": job.id,
        "chat_id": job.chat_id,
        "vod_url": job.vod_url,
        "status": job.status,
        "media_path": job.media_path,
        "audio_path": job.audio_path,
        "transcript_path": job.transcript_path,
        "summary_path": job.summary_path,
        "error_message": job.error_message,
    }


def _job_from_dict(item: dict[str, Any]) -> Job:
    return Job(
        id=int(item["id"]),
        chat_id=int(item["chat_id"]),
        vod_url=str(item["vod_url"]),
        status=str(item["status"]),
        media_path=item.get("media_path"),
        audio_path=item.get("audio_path"),
        transcript_path=item.get("transcript_path"),
        summary_path=item.get("summary_path"),
        error_message=item.get("error_message"),
    )
