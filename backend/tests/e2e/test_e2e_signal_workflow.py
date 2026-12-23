"""End-to-end test: Signal recommendation generation -> simulation -> admin approval -> audit log."""
import pytest
from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_e2e_signal_recommendation_to_approval(operator_client, zone_admin_client, signal_config):
    gen = operator_client.post("/api/signals/recommendations/generate/", {"signal_config_id": str(signal_config.id)}, format="json")
    assert gen.status_code == 201
    rec_id = gen.data["id"]

    sim = operator_client.post(f"/api/signals/recommendations/{rec_id}/simulate/", {}, format="json")
    assert sim.status_code == 200
    assert sim.data["simulation_result"]["simulation_mode"] is True

    app = zone_admin_client.post(f"/api/signals/recommendations/{rec_id}/approve/", {"notes": "E2E approved"}, format="json")
    assert app.status_code == 200
    assert app.data["status"] == "approved"
    assert AuditLog.objects.filter(action="signal.recommendation_approved", resource_id=str(rec_id)).exists()
