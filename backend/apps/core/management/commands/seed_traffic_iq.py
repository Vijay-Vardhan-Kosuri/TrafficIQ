"""Idempotent management command to seed TrafficIQ operational data."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.audit.models import AuditLog
from apps.cameras.models import Camera, CameraHealthLog, RoadSegment, TrafficZone
from apps.congestion.models import CongestionEvent
from apps.incidents.models import TrafficIncident
from apps.maintenance.models import MaintenanceRequest
from apps.notifications.models import Notification
from apps.prediction.models import TrafficPrediction
from apps.rbac.models import UserRoleAssignment
from apps.rbac.seed import ensure_rbac_seeded
from apps.settings.models import DEFAULT_SYSTEM_SETTINGS, SystemSetting
from apps.signal_optimization.models import SignalConfiguration, SignalRecommendation
from apps.traffic_density.models import TrafficDensityRecord
from apps.vehicle_detection.models import MLModelVersion

User = get_user_model()


class Command(BaseCommand):
    help = "Seed TrafficIQ with RBAC roles, demo accounts, zones, cameras, and analytics."

    def handle(self, *args, **options):
        role_map, _ = ensure_rbac_seeded()

        for key, cfg in DEFAULT_SYSTEM_SETTINGS.items():
            SystemSetting.objects.get_or_create(
                key=key,
                defaults={
                    "category": cfg["category"],
                    "value": cfg["value"],
                    "description": cfg["description"],
                },
            )

        zones_data = [
            (
                "ZONE-DT",
                "Downtown Corridor",
                40.7128,
                -74.0060,
                "Central business district arterial network",
            ),
            ("ZONE-HB", "Harbor Expressway", 40.7033, -74.0170, "Port & tunnel approach corridor"),
            ("ZONE-TP", "Tech Park Ring", 40.7282, -73.9942, "Midtown innovation district"),
            (
                "ZONE-AP",
                "Airport Arterial",
                40.6895,
                -73.9750,
                "Eastbound transit and airport express route",
            ),
        ]
        zones = {}
        for code, name, lat, lng, desc in zones_data:
            z, _ = TrafficZone.objects.get_or_create(
                code=code,
                defaults={"name": name, "center_lat": lat, "center_lng": lng, "description": desc},
            )
            zones[code] = z

        demo_users = [
            (
                "admin@traffic-iq.local",
                "superadmin",
                "TrafficIQ@2026!",
                "Elena",
                "Vance",
                "super_admin",
                True,
                [],
            ),
            (
                "zoneadmin@traffic-iq.local",
                "zoneadmin",
                "TrafficIQ@2026!",
                "Marcus",
                "Chen",
                "traffic_admin",
                False,
                [str(zones["ZONE-DT"].id), str(zones["ZONE-HB"].id)],
            ),
            (
                "operator@traffic-iq.local",
                "operator1",
                "TrafficIQ@2026!",
                "Priya",
                "Nair",
                "traffic_operator",
                False,
                [],
            ),
            (
                "analyst@traffic-iq.local",
                "analyst1",
                "TrafficIQ@2026!",
                "David",
                "Kim",
                "traffic_analyst",
                False,
                [],
            ),
            (
                "engineer@traffic-iq.local",
                "engineer1",
                "TrafficIQ@2026!",
                "Carlos",
                "Rivera",
                "maintenance_engineer",
                False,
                [],
            ),
            (
                "auditor@traffic-iq.local",
                "auditor1",
                "TrafficIQ@2026!",
                "Hannah",
                "Brooks",
                "city_auditor",
                False,
                [],
            ),
        ]
        created_users = {}
        for email, uname, pw, fn, ln, r_slug, is_su, z_ids in demo_users:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": uname,
                    "first_name": fn,
                    "last_name": ln,
                    "is_verified": True,
                    "is_staff": is_su,
                    "is_superuser": is_su,
                },
            )
            if created:
                u.set_password(pw)
                u.save()
            UserRoleAssignment.objects.get_or_create(
                user=u, role=role_map[r_slug], defaults={"zone_ids": z_ids}
            )
            created_users[r_slug] = u

        segments_spec = [
            (
                "RD-DT-01",
                "Broadway & 5th Ave",
                "ZONE-DT",
                4,
                45,
                40.7128,
                -74.0060,
                40.7142,
                -74.0045,
            ),
            (
                "RD-DT-02",
                "Civic Center Plaza",
                "ZONE-DT",
                3,
                40,
                40.7148,
                -74.0082,
                40.7160,
                -74.0062,
            ),
            (
                "RD-HB-01",
                "Harbor Tunnel Approach",
                "ZONE-HB",
                4,
                60,
                40.7033,
                -74.0170,
                40.7050,
                -74.0145,
            ),
            (
                "RD-TP-01",
                "Innovation Blvd North",
                "ZONE-TP",
                3,
                50,
                40.7282,
                -73.9942,
                40.7301,
                -73.9920,
            ),
            (
                "RD-AP-01",
                "Airport Eastbound Ramp",
                "ZONE-AP",
                3,
                70,
                40.6895,
                -73.9750,
                40.6915,
                -73.9712,
            ),
        ]
        segments = {}
        for rcode, rname, zcode, lanes, slimit, slat, slng, elat, elng in segments_spec:
            seg, _ = RoadSegment.objects.get_or_create(
                road_code=rcode,
                defaults={
                    "zone": zones[zcode],
                    "name": rname,
                    "lanes_count": lanes,
                    "speed_limit_kmh": slimit,
                    "start_lat": slat,
                    "start_lng": slng,
                    "end_lat": elat,
                    "end_lng": elng,
                },
            )
            segments[rcode] = seg

        cameras_spec = [
            (
                "CAM-DT-01",
                "Broadway Northbound Mast",
                "ZONE-DT",
                "RD-DT-01",
                40.7131,
                -74.0058,
                Camera.STATUS_ONLINE,
                68.5,
                "high",
                "heavy",
            ),
            (
                "CAM-DT-02",
                "Civic Center West",
                "ZONE-DT",
                "RD-DT-02",
                40.7152,
                -74.0079,
                Camera.STATUS_ONLINE,
                42.0,
                "moderate",
                "slow",
            ),
            (
                "CAM-HB-01",
                "Harbor Tunnel Portal",
                "ZONE-HB",
                "RD-HB-01",
                40.7038,
                -74.0162,
                Camera.STATUS_ONLINE,
                84.2,
                "critical",
                "severe",
            ),
            (
                "CAM-TP-01",
                "Innovation Blvd Gate",
                "ZONE-TP",
                "RD-TP-01",
                40.7288,
                -73.9935,
                Camera.STATUS_ONLINE,
                21.4,
                "low",
                "normal",
            ),
            (
                "CAM-AP-01",
                "Airport Toll Approach",
                "ZONE-AP",
                "RD-AP-01",
                40.6902,
                -73.9741,
                Camera.STATUS_MAINTENANCE,
                14.0,
                "low",
                "normal",
            ),
        ]

        now = timezone.now()
        pred_model, _ = MLModelVersion.objects.get_or_create(
            name="TrafficIQ-RandomForest",
            version="1.0.0",
            defaults={
                "model_type": MLModelVersion.TYPE_PREDICTION,
                "framework": "scikit-learn",
                "metrics": {"mae": 3.4, "rmse": 4.6, "r2": 0.89},
            },
        )

        for ccode, cname, zcode, rcode, lat, lng, cstatus, d_score, d_lvl, c_sev in cameras_spec:
            cam, created = Camera.objects.get_or_create(
                camera_code=ccode,
                defaults={
                    "name": cname,
                    "zone": zones[zcode],
                    "road_segment": segments[rcode],
                    "location_description": f"{segments[rcode].name} Intersection",
                    "latitude": lat,
                    "longitude": lng,
                    "ip_address": "10.24.12.10",
                    "stream_type": Camera.STREAM_RTSP,
                    "stream_url": f"rtsp://operator:secret@10.24.12.10:554/stream/{ccode.lower()}",
                    "status": cstatus,
                    "last_heartbeat": now,
                },
            )
            if created:
                CameraHealthLog.objects.create(
                    camera=cam, status=cstatus, latency_ms=16.4, packet_loss_pct=0.2
                )
                for h_offset in range(6):
                    t_end = now - timedelta(minutes=h_offset * 15)
                    val = max(5.0, min(98.0, d_score - h_offset * 2.5))
                    TrafficDensityRecord.objects.create(
                        camera=cam,
                        road_segment=segments[rcode],
                        vehicle_count=max(2, int((val / 100.0) * 35)),
                        density_score=round(val, 2),
                        density_level=d_lvl if h_offset == 0 else "moderate",
                        lane_densities={
                            "lane_1": round(val * 1.05, 1),
                            "lane_2": round(val * 0.92, 1),
                        },
                        interval_start=t_end - timedelta(minutes=15),
                        interval_end=t_end,
                    )
                if c_sev != "normal":
                    CongestionEvent.objects.create(
                        camera=cam,
                        road_segment=segments[rcode],
                        severity=c_sev,
                        density_score=d_score,
                        vehicle_accumulation=int((d_score / 100.0) * 35),
                        avg_speed_kmh=None,
                        speed_measurable=False,
                        is_active=True,
                        started_at=now - timedelta(minutes=22),
                        reason=f"Sustained density score {d_score:.1f} detected on {segments[rcode].name}",
                    )
                TrafficPrediction.objects.create(
                    camera=cam,
                    road_segment=segments[rcode],
                    model_version=pred_model,
                    horizon_minutes=30,
                    target_timestamp=now + timedelta(minutes=30),
                    predicted_density=round(min(96.0, d_score + 4.5), 2),
                    congestion_probability=round(min(0.97, d_score / 100.0), 4),
                    expected_condition=d_lvl,
                    confidence_lower=round(max(0.0, d_score - 2.5), 2),
                    confidence_upper=round(min(100.0, d_score + 11.5), 2),
                )
                sig_cfg, _ = SignalConfiguration.objects.get_or_create(
                    controller_id=f"CTRL-{ccode}",
                    defaults={
                        "zone": zones[zcode],
                        "road_segment": segments[rcode],
                        "camera": cam,
                        "intersection_name": segments[rcode].name,
                        "green_duration_sec": 42,
                        "yellow_duration_sec": 4,
                        "red_duration_sec": 44,
                        "cycle_length_sec": 90,
                        "priority_lane": "Lane 1",
                        "simulation_mode": True,
                    },
                )
                if c_sev in ("heavy", "severe"):
                    SignalRecommendation.objects.create(
                        signal_config=sig_cfg,
                        current_config={
                            "green_duration_sec": 42,
                            "yellow_duration_sec": 4,
                            "red_duration_sec": 44,
                            "cycle_length_sec": 90,
                            "priority_lane": "Lane 1",
                        },
                        recommended_config={
                            "green_duration_sec": 56,
                            "yellow_duration_sec": 4,
                            "red_duration_sec": 36,
                            "cycle_length_sec": 96,
                            "priority_lane": "Lane 1",
                        },
                        reason=f"High density ({d_score:.1f}) and {c_sev} congestion on {segments[rcode].name}.",
                        expected_benefit="Estimated 18-26% reduction in intersection queue delay",
                        congestion_severity=c_sev,
                        status=SignalRecommendation.STATUS_PENDING,
                    )

        if not TrafficIncident.objects.exists():
            TrafficIncident.objects.create(
                title="Harbor Tunnel Approach Bottleneck",
                incident_type="lane_blockage",
                severity=TrafficIncident.SEVERITY_HIGH,
                status=TrafficIncident.STATUS_OPEN,
                zone=zones["ZONE-HB"],
                road_segment=segments["RD-HB-01"],
                camera=Camera.objects.filter(camera_code="CAM-HB-01").first(),
                reported_by=created_users["traffic_operator"],
                description="Right-lane merge slowdown causing queue spillback toward Harbor Portal.",
            )

        if not MaintenanceRequest.objects.exists():
            ap_cam = Camera.objects.filter(camera_code="CAM-AP-01").first()
            if ap_cam:
                MaintenanceRequest.objects.create(
                    camera=ap_cam,
                    reported_by=created_users["maintenance_engineer"],
                    assigned_to=created_users["maintenance_engineer"],
                    issue_type="Optical Lens Calibration",
                    priority=MaintenanceRequest.PRIORITY_MEDIUM,
                    status=MaintenanceRequest.STATUS_IN_PROGRESS,
                    description="Scheduled firmware & lens recalibration for night-vision clarity.",
                )

        if not Notification.objects.exists():
            Notification.objects.create(
                target_role_slug="traffic_operator",
                zone=zones["ZONE-HB"],
                event_type="severe_congestion",
                severity=Notification.SEVERITY_CRITICAL,
                title="Severe Congestion at Harbor Tunnel Portal",
                message="Density reached 84.2 at CAM-HB-01. Review signal optimization recommendation.",
            )

        if not AuditLog.objects.exists():
            AuditLog.objects.create(
                user=created_users["super_admin"],
                user_email=created_users["super_admin"].email,
                action="system.seeded",
                resource_type="System",
                status=AuditLog.STATUS_SUCCESS,
                metadata={"zones": len(zones), "cameras": len(cameras_spec)},
            )

        self.stdout.write(self.style.SUCCESS("TrafficIQ database seeded successfully."))
