"""Unit tests for reports serializer."""
from apps.reports.views import ReportSerializer


def test_report_serializer_fields():
    fields = ReportSerializer.Meta.fields
    assert "title" in fields
    assert "export_format" in fields
