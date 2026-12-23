"""Test Traffic Operator cannot approve signal recommendations (403)."""
import pytest


@pytest.mark.django_db
def test_operator_cannot_approve_signal_recommendation(operator_client, signal_config):
    gen = operator_client.post(
        "/api/signals/recommendations/generate/",
        {"signal_config_id": str(signal_config.id)},
        format="json",
    )
    rec_id = gen.data["id"]
    approve_resp = operator_client.post(f"/api/signals/recommendations/{rec_id}/approve/", {}, format="json")
    assert approve_resp.status_code == 403
