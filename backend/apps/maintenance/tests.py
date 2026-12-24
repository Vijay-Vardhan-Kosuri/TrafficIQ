"""Maintenance request model tests."""

from django.test import TestCase

from apps.cameras.models import Camera, TrafficZone
from apps.maintenance.models import MaintenanceRequest


class MaintenanceModelTests(TestCase):
    def test_maintenance_request_defaults_open(self):
        zone = TrafficZone.objects.create(name="Z7", code="Z7", center_lat=40.7, center_lng=-74.0)
        cam = Camera.objects.create(
            name="C7",
            camera_code="C-7",
            zone=zone,
            location_description="Loc",
            latitude=40.7,
            longitude=-74.0,
        )
        req = MaintenanceRequest.objects.create(
            camera=cam, issue_type="Power", description="Check PSU"
        )
        self.assertEqual(req.status, MaintenanceRequest.STATUS_OPEN)
