"""Video processing model tests."""

from django.test import TestCase

from apps.video_processing.models import VideoProcessingJob


class VideoProcessingModelTests(TestCase):
    def test_job_default_status_pending(self):
        job = VideoProcessingJob.objects.create()
        self.assertEqual(job.status, VideoProcessingJob.STATUS_PENDING)
        self.assertEqual(job.progress_pct, 0.0)
