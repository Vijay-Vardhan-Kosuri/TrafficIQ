"""Test simulating a signal recommendation via API."""
import pytest


@pytest.mark.django_db
def test_simulate_signal_recommendation_api(operator_client, signal_config):
    gen = operator_client.post(
        "/api/signals/recommendations/generate/",
        {"signal_config_id": str(signal_config.id)},
        format="json",
    )
    rec_id = gen.data["id"]
    sim = operator_client.post(f"/api/signals/recommendations/{rec_id}/simulate/", {}, format="json")
    assert sim.status_code == 200
    assert sim.data["simulation_result"]["simulation_mode"] is True
    assert sim.data["simulation_result"]["physical_actuation"] is False
