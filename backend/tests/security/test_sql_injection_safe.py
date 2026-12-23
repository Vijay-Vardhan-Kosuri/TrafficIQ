"""Security test: SQL injection payloads in search/filter params are safely parameterized."""
import pytest


@pytest.mark.django_db
def test_sql_injection_in_search_params_safe(admin_client, camera):
    resp = admin_client.get("/api/cameras/?search=' OR '1'='1")
    assert resp.status_code == 200
    assert resp.data["count"] == 0
