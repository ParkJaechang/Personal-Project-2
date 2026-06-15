from __future__ import annotations

from dataclasses import replace

from soop_summary.submissions import Job, JobRepository


class JobWorkflow:
    def __init__(self, repository: JobRepository) -> None:
        self._repository = repository

    def attach_media(self, job_id: int, media_path: str) -> Job:
        job = self._find_job(job_id)
        return self._repository.update(
            replace(
                job,
                media_path=media_path,
                status="media_ready",
                error_message=None,
            )
        )

    def mark_failed(self, job_id: int, error_message: str) -> Job:
        job = self._find_job(job_id)
        return self._repository.update(
            replace(
                job,
                status="failed",
                error_message=error_message,
            )
        )

    def _find_job(self, job_id: int) -> Job:
        for job in self._repository.list_all():
            if job.id == job_id:
                return job
        raise ValueError(f"Job #{job_id} was not found.")
