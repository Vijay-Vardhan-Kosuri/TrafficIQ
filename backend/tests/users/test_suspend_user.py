"""Test user suspension and audit log creation."""
import pytest
from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_suspend_user_records_audit_log(admin_client, operator_user):
    resp = admin_client.post(f"/api/users/{operator_user.id}/suspend/")
    assert resp.status_code == 200
    assert resp.data["is_suspended"] is True
    assert AuditLog.objects.filter(action="user.suspended", resource_id=str(operator_user.id)).exists()
