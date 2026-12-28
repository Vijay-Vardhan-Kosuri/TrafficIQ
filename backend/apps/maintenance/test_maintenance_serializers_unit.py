"""Unit tests for maintenance request serializer."""
from apps.maintenance.views import MaintenanceRequestSerializer


def test_maintenance_request_serializer_fields():
    fields = MaintenanceRequestSerializer.Meta.fields
    assert "camera" in fields
    assert "status" in fields
