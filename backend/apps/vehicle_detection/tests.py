"""Vehicle detection model tests."""

from django.test import TestCase

from apps.vehicle_detection.models import MLModelVersion


class VehicleDetectionModelTests(TestCase):
    def test_ml_model_version_str(self):
        m = MLModelVersion.objects.create(
            name="YOLO", version="8.0", model_type=MLModelVersion.TYPE_DETECTION
        )
        self.assertEqual(str(m), "YOLO v8.0")
