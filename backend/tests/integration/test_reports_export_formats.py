"""Test CSV, Excel, and PDF report generation and download."""
import pytest
from apps.traffic_density.models import TrafficDensityRecord
from django.utils import timezone


@pytest.mark.django_db
@pytest.mark.parametrize("fmt", ["csv", "xlsx", "pdf"])
def test_generate_and_download_reports(analyst_client, camera, fmt):
    now = timezone.now()
    TrafficDensityRecord.objects.create(camera=camera, vehicle_count=12, density_score=34.0, density_level="moderate", interval_start=now, interval_end=now)
    gen = analyst_client.post(
        "/api/reports/generate/",
        {"report_type": "traffic_density", "export_format": fmt, "title": f"Test {fmt}"},
        format="json",
    )
    assert gen.status_code == 201
    assert gen.data["row_count"] >= 1
    dl = analyst_client.get(f"/api/reports/{gen.data['id']}/download/")
    assert dl.status_code == 200
