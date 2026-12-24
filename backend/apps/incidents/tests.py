"""Traffic incident model tests."""

from django.test import TestCase

from apps.cameras.models import TrafficZone
from apps.incidents.models import TrafficIncident


class IncidentModelTests(TestCase):
    def test_incident_soft_delete(self):
        zone = TrafficZone.objects.create(name="Z6", code="Z6", center_lat=40.7, center_lng=-74.0)
        inc = TrafficIncident.objects.create(title="Slowdown", zone=zone, description="Queue")
        inc.delete()
        self.assertFalse(TrafficIncident.objects.filter(id=inc.id).exists())
        self.assertTrue(TrafficIncident.all_objects.filter(id=inc.id, is_deleted=True).exists())
