"""Test user soft deactivation on DELETE /api/users/{id}/."""
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
def test_delete_user_deactivates_account(admin_client, operator_user):
    resp = admin_client.delete(f"/api/users/{operator_user.id}/")
    assert resp.status_code == 204
    operator_user.refresh_from_db()
    assert operator_user.is_active is False
