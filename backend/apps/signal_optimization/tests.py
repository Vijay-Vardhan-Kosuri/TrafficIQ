"""Signal optimization model tests."""

from django.test import TestCase

from apps.cameras.models import TrafficZone
from apps.signal_optimization.models import SignalConfiguration


class SignalConfigModelTests(TestCase):
    def test_signal_config_defaults_to_simulation_mode(self):
        zone = TrafficZone.objects.create(name="Z5", code="Z5", center_lat=40.7, center_lng=-74.0)
        cfg = SignalConfiguration.objects.create(
            zone=zone, intersection_name="5th & Main", controller_id="CTRL-5"
        )
        self.assertTrue(cfg.simulation_mode)
