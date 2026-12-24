"""Audit log immutability tests."""

from django.test import TestCase

from apps.audit.models import AuditLog


class AuditModelTests(TestCase):
    def test_audit_log_cannot_be_updated_or_deleted(self):
        log = AuditLog.objects.create(action="test.action", resource_type="System")
        with self.assertRaises(PermissionError):
            log.delete()
        with self.assertRaises(PermissionError):
            log.action = "tamper"
            log.save()
