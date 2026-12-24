"""System settings fallback tests."""

from django.test import TestCase

from apps.settings.models import get_setting_value


class SystemSettingsTests(TestCase):
    def test_default_density_thresholds_available(self):
        val = get_setting_value("density.thresholds")
        self.assertIn("low_max", val)
        self.assertIn("moderate_max", val)
