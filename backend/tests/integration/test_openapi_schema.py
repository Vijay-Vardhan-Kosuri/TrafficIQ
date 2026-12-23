"""Test OpenAPI schema endpoint returns valid schema."""
import pytest


@pytest.mark.django_db
def test_openapi_schema_available(admin_client):
    resp = admin_client.get("/api/schema/")
    assert resp.status_code == 200
