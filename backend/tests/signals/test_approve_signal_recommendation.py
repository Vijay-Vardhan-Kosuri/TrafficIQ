"""Test Traffic Control Admin can approve signal recommendation and updates history."""
import pytest
from apps.signal_optimization.models import SignalApprovalHistory


@pytest.mark.django_db
def test_admin_approves_signal_recommendation(zone_admin_client, signal_config):
    gen = zone_admin_client.post(
        "/api/signals/recommendations/generate/",
        {"signal_config_id": str(signal_config.id)},
        format="json",
    )
    rec_id = gen.data["id"]
    app_resp = zone_admin_client.post(
        f"/api/signals/recommendations/{rec_id}/approve/",
        {"notes": "Approved for evening peak"},
        format="json",
    )
    assert app_resp.status_code == 200
    assert app_resp.data["status"] == "approved"
    assert SignalApprovalHistory.objects.filter(recommendation_id=rec_id, action="approved").exists()
