"""Traffic density model tests."""

from django.test import TestCase
from django.utils import timezone

from apps.cameras.models import Camera, TrafficZone
from apps.traffic_density.models import TrafficDensityRecord


class TrafficDensityModelTests(TestCase):
    def test_density_record_creation(self):
        zone = TrafficZone.objects.create(name="Z2", code="Z2", center_lat=40.7, center_lng=-74.0)
        cam = Camera.objects.create(
            name="C2",
            camera_code="C-2",
            zone=zone,
            location_description="Loc",
            latitude=40.7,
            longitude=-74.0,
        )
        now = timezone.now()
        rec = TrafficDensityRecord.objects.create(
            camera=cam,
            vehicle_count=10,
            density_score=30.0,
            density_level="moderate",
            interval_start=now,
            interval_end=now,
        )
        self.assertEqual(rec.density_level, "moderate")
