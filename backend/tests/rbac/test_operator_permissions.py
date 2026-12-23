"""Test Traffic Operator permissions and restrictions."""
import pytest


@pytest.mark.django_db
def test_operator_can_view_dashboard_but_cannot_manage_roles(operator_client):
    assert operator_client.get("/api/dashboard/overview/").status_code == 200
    assert operator_client.get("/api/cameras/").status_code == 200
    assert operator_client.post("/api/roles/", {"name": "Fake", "slug": "fake"}, format="json").status_code == 403
    assert operator_client.get("/api/users/").status_code == 403
