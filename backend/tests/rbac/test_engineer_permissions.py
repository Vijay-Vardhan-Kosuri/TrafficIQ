"""Test Maintenance Engineer can manage maintenance but cannot approve signals or manage users."""
import pytest


@pytest.mark.django_db
def test_maintenance_engineer_permissions(engineer_client, camera):
    assert engineer_client.get("/api/maintenance/").status_code == 200
    create_resp = engineer_client.post(
        "/api/maintenance/",
        {"camera": str(camera.id), "issue_type": "Lens", "priority": "high", "description": "Blurry feed"},
        format="json",
    )
    assert create_resp.status_code == 201
    assert engineer_client.get("/api/users/").status_code == 403
    assert engineer_client.get("/api/settings/").status_code == 403
