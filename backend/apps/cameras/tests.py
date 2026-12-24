"""Camera credential masking and zone tests."""

from django.test import TestCase

from apps.cameras.models import Camera, TrafficZone


class CameraModelTests(TestCase):
    def test_masked_stream_url_redacts_credentials(self):
        zone = TrafficZone.objects.create(name="Z1", code="Z1", center_lat=40.7, center_lng=-74.0)
        cam = Camera.objects.create(
            name="Cam",
            camera_code="C-1",
            zone=zone,
            location_description="Main",
            latitude=40.7,
            longitude=-74.0,
            stream_url="rtsp://admin:MySecret123@10.0.0.5:554/stream",
        )
        self.assertNotIn("MySecret123", cam.masked_stream_url)
        self.assertIn("***:***", cam.masked_stream_url)
