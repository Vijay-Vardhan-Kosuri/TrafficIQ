"""Test admin can update density thresholds via API and operator cannot."""
import pytest


@pytest.mark.django_db
def test_density_thresholds_configuration_permissions(admin_client, operator_client):
    denied = operator_client.put(
        "/api/traffic/density/thresholds/",
        {"low_max": 10, "moderate_max": 30, "high_max": 55},
        format="json",
    )
    assert denied.status_code == 403

    ok = admin_client.put(
        "/api/traffic/density/thresholds/",
        {"low_max": 10, "moderate_max": 30, "high_max": 55},
        format="json",
    )
    assert ok.status_code == 200
    assert ok.data["low_max"] == 10
