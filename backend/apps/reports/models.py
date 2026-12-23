"""Report model for generated PDF, CSV, and Excel operational reports."""
from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Report(TimeStampedModel):
    """Generated traffic, congestion, detection, or optimization report."""

    FORMAT_PDF = "pdf"
    FORMAT_CSV = "csv"
    FORMAT_XLSX = "xlsx"
    FORMAT_CHOICES = [
        (FORMAT_PDF, "PDF"),
        (FORMAT_CSV, "CSV"),
        (FORMAT_XLSX, "Excel (XLSX)"),
    ]

    title = models.CharField(max_length=200)
    report_type = models.CharField(max_length=60, db_index=True)
    export_format = models.CharField(max_length=10, choices=FORMAT_CHOICES, default=FORMAT_CSV)
    filters = models.JSONField(default=dict, blank=True)
    file_path = models.CharField(max_length=500, blank=True)
    row_count = models.PositiveIntegerField(default=0)
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="generated_reports"
    )

    class Meta:
        db_table = "tiq_reports"
        ordering = ["-created_at"]
