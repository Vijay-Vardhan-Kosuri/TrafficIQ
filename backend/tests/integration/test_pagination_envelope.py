"""Test standard pagination envelope on list endpoints."""
import pytest


@pytest.mark.django_db
def test_pagination_envelope_structure(admin_client, rbac_roles):
    resp = admin_client.get("/api/permissions/?page=1&page_size=5")
    assert resp.status_code == 200
    assert resp.data["page"] == 1
    assert resp.data["page_size"] == 5
    assert len(resp.data["results"]) == 5
    assert resp.data["total_pages"] >= 2
