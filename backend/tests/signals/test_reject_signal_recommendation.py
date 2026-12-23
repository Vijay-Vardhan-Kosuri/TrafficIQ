"""Test rejecting a signal recommendation records history without mutating SignalConfiguration."""
import pytest
from apps.signal_optimization.models import SignalApprovalHistory


@pytest.mark.django_db
def test_reject_signal_recommendation(zone_admin_client, signal_config):
    orig_green = signal_config.green_duration_sec
    gen = zone_admin_client.post(
        "/api/signals/recommendations/generate/",
        {"signal_config_id": str(signal_config.id)},
        format="json",
    )
    rec_id = gen.data["id"]
    rej = zone_admin_client.post(f"/api/signals/recommendations/{rec_id}/reject/", {"notes": "Not needed"}, format="json")
    assert rej.status_code == 200
    assert rej.data["status"] == "rejected"
    signal_config.refresh_from_db()
    assert signal_config.green_duration_sec == orig_green
    assert SignalApprovalHistory.objects.filter(recommendation_id=rec_id, action="rejected").exists()
