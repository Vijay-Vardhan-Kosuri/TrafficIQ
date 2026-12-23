"""Test signal approval history endpoint."""
import pytest


@pytest.mark.django_db
def test_signal_approval_history_endpoint(auditor_client, zone_admin_client, signal_config):
    gen = zone_admin_client.post("/api/signals/recommendations/generate/", {"signal_config_id": str(signal_config.id)}, format="json")
    zone_admin_client.post(f"/api/signals/recommendations/{gen.data['id']}/approve/", {}, format="json")
    hist = auditor_client.get("/api/signals/history/")
    assert hist.status_code == 200
    assert hist.data["count"] >= 1
