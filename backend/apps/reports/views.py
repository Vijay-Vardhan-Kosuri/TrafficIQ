"""Views & serializers for Reports and Analytics (PDF, CSV, Excel exports from real DB records)."""
import csv
from pathlib import Path

from django.conf import settings
from django.http import FileResponse
from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.audit.models import record_audit_event
from apps.cameras.models import CameraHealthLog
from apps.congestion.models import CongestionEvent
from apps.incidents.models import TrafficIncident
from apps.prediction.models import TrafficPrediction
from apps.rbac.permissions import HasPermission
from apps.reports.models import Report
from apps.signal_optimization.models import SignalRecommendation
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import VehicleDetection


class ReportSerializer(serializers.ModelSerializer):
    generated_by_email = serializers.CharField(source="generated_by.email", read_only=True)

    class Meta:
        model = Report
        fields = [
            "id",
            "title",
            "report_type",
            "export_format",
            "filters",
            "file_path",
            "row_count",
            "generated_by",
            "generated_by_email",
            "created_at",
        ]


def _collect_report_rows(report_type: str, filters: dict) -> tuple[list[str], list[list]]:
    """Query actual DB records based on report_type and optional filters."""
    camera_id = filters.get("camera_id")
    if report_type in ("traffic_density", "daily_traffic", "weekly_traffic", "monthly_traffic"):
        qs = TrafficDensityRecord.objects.select_related("camera").all()
        if camera_id:
            qs = qs.filter(camera_id=camera_id)
        headers = ["Camera", "Vehicle Count", "Density Score", "Density Level", "Interval Start"]
        rows = [
            [
                r.camera.camera_code,
                r.vehicle_count,
                r.density_score,
                r.density_level,
                r.interval_start.isoformat(),
            ]
            for r in qs[:500]
        ]
        return headers, rows

    if report_type == "congestion":
        qs = CongestionEvent.objects.select_related("camera").all()
        if camera_id:
            qs = qs.filter(camera_id=camera_id)
        headers = ["Camera", "Severity", "Density Score", "Accumulation", "Active", "Started At"]
        rows = [
            [
                e.camera.camera_code,
                e.severity,
                e.density_score,
                e.vehicle_accumulation,
                str(e.is_active),
                e.started_at.isoformat(),
            ]
            for e in qs[:500]
        ]
        return headers, rows

    if report_type == "vehicle_classification":
        qs = VehicleDetection.objects.select_related("camera").all()
        if camera_id:
            qs = qs.filter(camera_id=camera_id)
        headers = ["Camera", "Vehicle Class", "Confidence", "Frame", "Timestamp(s)"]
        rows = [
            [
                d.camera.camera_code if d.camera else "-",
                d.vehicle_class,
                d.confidence,
                d.frame_number,
                d.timestamp_sec,
            ]
            for d in qs[:500]
        ]
        return headers, rows

    if report_type == "signal_optimization":
        qs = SignalRecommendation.objects.select_related("signal_config").all()
        headers = ["Intersection", "Status", "Severity", "Expected Benefit", "Created At"]
        rows = [
            [
                s.signal_config.intersection_name,
                s.status,
                s.congestion_severity,
                s.expected_benefit,
                s.created_at.isoformat(),
            ]
            for s in qs[:500]
        ]
        return headers, rows

    if report_type == "prediction":
        qs = TrafficPrediction.objects.select_related("camera").all()
        headers = ["Camera", "Horizon (min)", "Predicted Density", "Congestion Prob", "Expected Condition"]
        rows = [
            [
                p.camera.camera_code,
                p.horizon_minutes,
                p.predicted_density,
                p.congestion_probability,
                p.expected_condition,
            ]
            for p in qs[:500]
        ]
        return headers, rows

    if report_type == "camera_performance":
        qs = CameraHealthLog.objects.select_related("camera").all()
        headers = ["Camera", "Status", "Latency (ms)", "Packet Loss (%)", "Recorded At"]
        rows = [
            [
                h.camera.camera_code,
                h.status,
                h.latency_ms or 0,
                h.packet_loss_pct,
                h.created_at.isoformat(),
            ]
            for h in qs[:500]
        ]
        return headers, rows

    # Default: incidents
    qs = TrafficIncident.objects.select_related("zone", "camera").all()
    headers = ["Title", "Zone", "Severity", "Status", "Created At"]
    rows = [
        [i.title, i.zone.name, i.severity, i.status, i.created_at.isoformat()]
        for i in qs[:500]
    ]
    return headers, rows


class ReportViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Report.objects.select_related("generated_by").all()
    serializer_class = ReportSerializer
    permission_classes = [HasPermission]
    permission_map = {
        "list": "reports.view",
        "retrieve": "reports.view",
        "download": "reports.view",
        "generate": "reports.export",
    }
    filterset_fields = ["report_type", "export_format"]

    @action(detail=False, methods=["post"])
    def generate(self, request):
        report_type = request.data.get("report_type", "traffic_density")
        export_format = request.data.get("export_format", "csv").lower()
        if export_format not in ("csv", "xlsx", "pdf"):
            return Response(
                {"error": True, "message": "Unsupported export_format. Choose pdf, csv, or xlsx."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        title = request.data.get("title") or f"{report_type.replace('_', ' ').title()} Report"
        filters = request.data.get("filters", {})

        headers, rows = _collect_report_rows(report_type, filters)
        report_dir = Path(settings.MEDIA_ROOT) / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)

        report = Report.objects.create(
            title=title,
            report_type=report_type,
            export_format=export_format,
            filters=filters,
            row_count=len(rows),
            generated_by=request.user,
        )
        out_path = report_dir / f"report_{report.id}.{export_format}"

        if export_format == "csv":
            with open(out_path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh)
                writer.writerow(headers)
                writer.writerows(rows)
        elif export_format == "xlsx":
            wb = Workbook()
            ws = wb.active
            ws.title = "TrafficIQ Report"
            ws.append(headers)
            for row in rows:
                ws.append(row)
            wb.save(out_path)
        elif export_format == "pdf":
            c = canvas.Canvas(str(out_path), pagesize=letter)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(40, 750, f"TrafficIQ - {title}")
            c.setFont("Helvetica", 9)
            c.drawString(40, 732, f"Type: {report_type} | Rows: {len(rows)}")
            y = 705
            c.setFont("Helvetica-Bold", 8)
            c.drawString(40, y, " | ".join(str(h) for h in headers))
            y -= 16
            c.setFont("Helvetica", 8)
            for row in rows[:38]:
                c.drawString(40, y, " | ".join(str(col)[:24] for col in row))
                y -= 14
                if y < 50:
                    break
            c.save()

        report.file_path = str(out_path)
        report.save(update_fields=["file_path", "updated_at"])
        record_audit_event(
            user=request.user,
            action="report.generated",
            resource_type="Report",
            resource_id=report.id,
            metadata={"report_type": report_type, "format": export_format, "rows": len(rows)},
        )
        return Response(ReportSerializer(report).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["get"])
    def download(self, request, pk=None):
        report = self.get_object()
        if not report.file_path or not Path(report.file_path).exists():
            return Response({"error": True, "message": "Report file not found."}, status=404)
        return FileResponse(open(report.file_path, "rb"), as_attachment=True, filename=Path(report.file_path).name)
