"""Test City Authority / Read-Only Auditor cannot mutate any operational resource."""
import pytest


@pytest.mark.django_db
def test_auditor_read_only_enforcement(auditor_client, traffic_zone):
    assert auditor_client.get("/api/dashboard/overview/").status_code == 200
    assert auditor_client.get("/api/audit-logs/").status_code == 200
    assert auditor_client.post("/api/incidents/", {"title": "Test", "zone": str(traffic_zone.id), "description": "D"}, format="json").status_code == 403
    assert auditor_client.post("/api/reports/generate/", {"report_type": "traffic_density"}, format="json").status_code == 403
