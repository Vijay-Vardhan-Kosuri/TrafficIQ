"""Test unauthenticated requests return 401 Unauthorized."""
import pytest


@pytest.mark.django_db
def test_unauthenticated_requests_rejected(api_client):
    assert api_client.get("/api/cameras/").status_code == 401
    assert api_client.get("/api/users/").status_code == 401
    assert api_client.get("/api/dashboard/overview/").status_code == 401
    assert api_client.get("/api/audit-logs/").status_code == 401
