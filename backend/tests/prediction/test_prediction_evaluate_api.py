"""Test prediction evaluation endpoint returns validation metrics."""
import pytest


@pytest.mark.django_db
def test_prediction_evaluate_endpoint(analyst_client):
    resp = analyst_client.get("/api/traffic/predictions/evaluate/")
    assert resp.status_code == 200
    assert "mae" in resp.data["validation_metrics"]
    assert "rmse" in resp.data["validation_metrics"]
    assert "r2" in resp.data["validation_metrics"]
