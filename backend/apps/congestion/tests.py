"""Congestion event model tests."""

from django.test import TestCase
from django.utils import timezone

from apps.cameras.models import Camera, TrafficZone
from apps.congestion.models import CongestionEvent


class CongestionModelTests(TestCase):
    def test_congestion_event_speed_flag(self):
        zone = TrafficZone.objects.create(name="Z3", code="Z3", center_lat=40.7, center_lng=-74.0)
        cam = Camera.objects.create(
            name="C3",
            camera_code="C-3",
            zone=zone,
            location_description="Loc",
            latitude=40.7,
            longitude=-74.0,
        )
        ev = CongestionEvent.objects.create(
            camera=cam, severity="heavy", density_score=65.0, started_at=timezone.now()
        )
        self.assertFalse(ev.speed_measurable)
        self.assertIsNone(ev.avg_speed_kmh)
