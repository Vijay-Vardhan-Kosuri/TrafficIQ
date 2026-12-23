"""End-to-end test: Incident creation -> Density analytics -> CSV/PDF report export."""
import pytest
from apps.traffic_density.models import TrafficDensityRecord
from django.utils import timezone


@pytest.mark.django_db
def test_e2e_analytics_to_report_export(operator_client, analyst_client, traffic_zone, camera):
    now = timezone.now()
    TrafficDensityRecord.objects.create(camera=camera, vehicle_count=20, density_score=65.0, density_level="high", interval_start=now, interval_end=now)
    inc = operator_client.post(
        "/api/incidents/",
        {"title": "E2E Bottleneck", "severity": "high", "zone": str(traffic_zone.id), "camera": str(camera.id), "description": "Queue"},
        format="json",
    )
    assert inc.status_code == 201

    rep = analyst_client.post("/api/reports/generate/", {"report_type": "traffic_density", "export_format": "csv"}, format="json")
    assert rep.status_code == 201
    dl = analyst_client.get(f"/api/reports/{rep.data['id']}/download/")
    assert dl.status_code == 200
