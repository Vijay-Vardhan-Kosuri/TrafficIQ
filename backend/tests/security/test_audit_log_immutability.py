"""Security test: Audit logs are immutable at both API and ORM levels."""
import pytest
from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_audit_log_immutability(admin_client, super_admin_user):
    log = AuditLog.objects.create(user=super_admin_user, user_email=super_admin_user.email, action="sec.test", resource_type="System")
    with pytest.raises(PermissionError):
        log.action = "tampered"
        log.save()
    with pytest.raises(PermissionError):
        log.delete()

    assert admin_client.delete(f"/api/audit-logs/{log.id}/").status_code == 405
    assert admin_client.patch(f"/api/audit-logs/{log.id}/", {"action": "tampered"}, format="json").status_code == 405
