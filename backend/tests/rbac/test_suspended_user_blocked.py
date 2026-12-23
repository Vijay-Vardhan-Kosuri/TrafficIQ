"""Test suspended user cannot access protected APIs even with valid JWT."""
import pytest


@pytest.mark.django_db
def test_suspended_user_denied_access(operator_client, operator_user):
    operator_user.is_suspended = True
    operator_user.save()
    resp = operator_client.get("/api/dashboard/overview/")
    assert resp.status_code == 403
