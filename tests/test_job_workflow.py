from unittest import TestCase

from soop_summary.job_workflow import JobWorkflow
from soop_summary.submissions import MemoryJobRepository, SubmitService


class JobWorkflowTests(TestCase):
    def test_attach_media_marks_job_media_ready(self):
        repository = MemoryJobRepository()
        job = SubmitService(repository=repository).submit(
            chat_id=100,
            vod_url="https://vod.sooplive.co.kr/player/123",
        )
        workflow = JobWorkflow(repository)

        updated = workflow.attach_media(job_id=job.id, media_path="C:/vods/123.mp4")

        self.assertEqual(updated.status, "media_ready")
        self.assertEqual(updated.media_path, "C:/vods/123.mp4")

    def test_mark_failed_records_error_message(self):
        repository = MemoryJobRepository()
        job = SubmitService(repository=repository).submit(
            chat_id=100,
            vod_url="https://vod.sooplive.co.kr/player/123",
        )
        workflow = JobWorkflow(repository)

        updated = workflow.mark_failed(job_id=job.id, error_message="ffmpeg missing")

        self.assertEqual(updated.status, "failed")
        self.assertEqual(updated.error_message, "ffmpeg missing")

    def test_missing_job_is_rejected(self):
        workflow = JobWorkflow(MemoryJobRepository())

        with self.assertRaises(ValueError):
            workflow.attach_media(job_id=999, media_path="C:/vods/123.mp4")
