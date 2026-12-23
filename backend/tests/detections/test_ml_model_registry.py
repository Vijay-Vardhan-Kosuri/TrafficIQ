"""Test MLModelVersion registry API."""
import pytest
from apps.vehicle_detection.models import MLModelVersion


@pytest.mark.django_db
def test_ml_model_version_api(operator_client):
    MLModelVersion.objects.create(name="TrafficIQ-CV", version="1.0.0", model_type="detection", framework="opencv")
    resp = operator_client.get("/api/models/")
    assert resp.status_code == 200
    assert resp.data["count"] >= 1
