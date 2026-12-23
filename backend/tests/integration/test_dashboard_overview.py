"""Test dashboard overview endpoint aggregates real DB counts."""
import pytest


@pytest.mark.django_db
def test_dashboard_overview_aggregation(operator_client, camera):
    resp = operator_client.get("/api/dashboard/overview/")
    assert resp.status_code == 200
    assert resp.data["kpis"]["total_cameras"] >= 1
    assert "recent_density" in resp.data
    assert "recent_activity" in resp.data
