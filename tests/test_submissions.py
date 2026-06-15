from unittest import TestCase

from soop_summary.submissions import SubmitService


class SubmissionTests(TestCase):
    def test_soop_vod_link_creates_queued_job(self):
        service = SubmitService()

        job = service.submit(chat_id=100, vod_url="https://vod.sooplive.co.kr/player/123")

        self.assertEqual(job.status, "queued")
        self.assertEqual(job.chat_id, 100)

    def test_non_soop_link_is_rejected(self):
        service = SubmitService()

        with self.assertRaises(ValueError):
            service.submit(chat_id=100, vod_url="https://example.com/video")
