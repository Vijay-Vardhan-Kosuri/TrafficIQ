"""Report model tests."""

from django.test import TestCase

from apps.reports.models import Report


class ReportModelTests(TestCase):
    def test_report_default_format_csv(self):
        r = Report.objects.create(title="Daily Summary", report_type="traffic_density")
        self.assertEqual(r.export_format, Report.FORMAT_CSV)
