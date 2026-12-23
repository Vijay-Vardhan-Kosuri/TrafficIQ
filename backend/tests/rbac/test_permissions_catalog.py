"""Test permission catalog listing and filtering."""
import pytest


@pytest.mark.django_db
def test_permissions_catalog_filter_by_module(admin_client, rbac_roles):
    resp = admin_client.get("/api/permissions/?module=cameras")
    assert resp.status_code == 200
    codes = [p["code"] for p in resp.data["results"]]
    assert "cameras.view" in codes
    assert "cameras.manage" in codes
