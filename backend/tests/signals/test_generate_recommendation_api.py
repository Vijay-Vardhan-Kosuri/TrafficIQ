"""Test generating a signal recommendation via API."""
import pytest


@pytest.mark.django_db
def test_generate_signal_recommendation_api(operator_client, signal_config):
    resp = operator_client.post(
        "/api/signals/recommendations/generate/",
        {"signal_config_id": str(signal_config.id)},
        format="json",
    )
    assert resp.status_code == 201
    assert resp.data["status"] == "pending"
    assert resp.data["reason"] != ""
