"""Traffic prediction model tests."""

from django.test import TestCase
from django.utils import timezone

from apps.cameras.models import Camera, TrafficZone
from apps.prediction.models import TrafficPrediction


class PredictionModelTests(TestCase):
    def test_prediction_creation(self):
        zone = TrafficZone.objects.create(name="Z4", code="Z4", center_lat=40.7, center_lng=-74.0)
        cam = Camera.objects.create(
            name="C4",
            camera_code="C-4",
            zone=zone,
            location_description="Loc",
            latitude=40.7,
            longitude=-74.0,
        )
        pred = TrafficPrediction.objects.create(
            camera=cam,
            horizon_minutes=30,
            target_timestamp=timezone.now(),
            predicted_density=48.0,
            congestion_probability=0.45,
        )
        self.assertEqual(pred.horizon_minutes, 30)
