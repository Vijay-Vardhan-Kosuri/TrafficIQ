"""Unit tests for incidents serializer."""
from apps.incidents.views import TrafficIncidentSerializer


def test_traffic_incident_serializer_fields():
    fields = TrafficIncidentSerializer.Meta.fields
    assert "incident_type" in fields
    assert "status" in fields
