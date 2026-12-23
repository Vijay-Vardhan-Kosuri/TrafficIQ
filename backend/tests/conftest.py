"""Shared pytest fixtures for TrafficIQ backend and integration tests."""
import pytest
from apps.cameras.models import Camera, RoadSegment, TrafficZone
from apps.rbac.models import UserRoleAssignment
from apps.rbac.seed import ensure_rbac_seeded
from apps.signal_optimization.models import SignalConfiguration
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from ai_engine.video_utils import generate_synthetic_traffic_video

User = get_user_model()


@pytest.fixture
def rbac_roles(db):
    role_map, perm_map = ensure_rbac_seeded()
    return role_map


@pytest.fixture
def traffic_zone(db):
    return TrafficZone.objects.create(
        name="Test Downtown Zone",
        code="ZONE-TEST-1",
        city="Test City",
        center_lat=40.7128,
        center_lng=-74.0060,
    )


@pytest.fixture
def second_zone(db):
    return TrafficZone.objects.create(
        name="Test Harbor Zone",
        code="ZONE-TEST-2",
        city="Test City",
        center_lat=40.7033,
        center_lng=-74.0170,
    )


@pytest.fixture
def road_segment(db, traffic_zone):
    return RoadSegment.objects.create(
        zone=traffic_zone,
        name="Main Arterial",
        road_code="RD-TEST-01",
        lanes_count=4,
        speed_limit_kmh=50,
        start_lat=40.7128,
        start_lng=-74.0060,
        end_lat=40.7140,
        end_lng=-74.0040,
    )


@pytest.fixture
def camera(db, traffic_zone, road_segment):
    return Camera.objects.create(
        name="Test Mast Cam 1",
        camera_code="CAM-TEST-01",
        zone=traffic_zone,
        road_segment=road_segment,
        location_description="Main Arterial & 1st",
        latitude=40.7130,
        longitude=-74.0055,
        stream_type=Camera.STREAM_RTSP,
        stream_url="rtsp://admin:SuperSecretPass@10.0.0.10:554/stream1",
        status=Camera.STATUS_ONLINE,
    )


@pytest.fixture
def second_zone_camera(db, second_zone):
    return Camera.objects.create(
        name="Harbor Cam 2",
        camera_code="CAM-TEST-02",
        zone=second_zone,
        location_description="Harbor Portal",
        latitude=40.7035,
        longitude=-74.0165,
        stream_type=Camera.STREAM_UPLOAD,
        status=Camera.STATUS_ONLINE,
    )


@pytest.fixture
def signal_config(db, traffic_zone, road_segment, camera):
    return SignalConfiguration.objects.create(
        zone=traffic_zone,
        road_segment=road_segment,
        camera=camera,
        intersection_name="Main Arterial & 1st",
        controller_id="CTRL-TEST-01",
        green_duration_sec=40,
        yellow_duration_sec=4,
        red_duration_sec=45,
        cycle_length_sec=89,
        priority_lane="Lane 1",
        simulation_mode=True,
    )


def _make_user_with_role(role_map, role_slug: str, email: str, username: str, zone_ids=None, is_super=False):
    user = User.objects.create_user(
        email=email,
        username=username,
        password="StrongPassword@2026!",
        is_verified=True,
        is_superuser=is_super,
        is_staff=is_super,
    )
    UserRoleAssignment.objects.create(
        user=user,
        role=role_map[role_slug],
        zone_ids=zone_ids or [],
    )
    return user


@pytest.fixture
def super_admin_user(db, rbac_roles):
    return _make_user_with_role(rbac_roles, "super_admin", "super@test.local", "super_u", is_super=True)


@pytest.fixture
def traffic_admin_user(db, rbac_roles, traffic_zone):
    return _make_user_with_role(
        rbac_roles, "traffic_admin", "tadmin@test.local", "tadmin_u", zone_ids=[str(traffic_zone.id)]
    )


@pytest.fixture
def operator_user(db, rbac_roles):
    return _make_user_with_role(rbac_roles, "traffic_operator", "op@test.local", "op_u")


@pytest.fixture
def analyst_user(db, rbac_roles):
    return _make_user_with_role(rbac_roles, "traffic_analyst", "analyst@test.local", "analyst_u")


@pytest.fixture
def engineer_user(db, rbac_roles):
    return _make_user_with_role(rbac_roles, "maintenance_engineer", "eng@test.local", "eng_u")


@pytest.fixture
def auditor_user(db, rbac_roles):
    return _make_user_with_role(rbac_roles, "city_auditor", "audit@test.local", "audit_u")


def auth_client_for(user) -> APIClient:
    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_client(super_admin_user):
    return auth_client_for(super_admin_user)


@pytest.fixture
def operator_client(operator_user):
    return auth_client_for(operator_user)


@pytest.fixture
def analyst_client(analyst_user):
    return auth_client_for(analyst_user)


@pytest.fixture
def engineer_client(engineer_user):
    return auth_client_for(engineer_user)


@pytest.fixture
def auditor_client(auditor_user):
    return auth_client_for(auditor_user)


@pytest.fixture
def zone_admin_client(traffic_admin_user):
    return auth_client_for(traffic_admin_user)


@pytest.fixture
def synthetic_video_path(tmp_path):
    out = tmp_path / "test_traffic.avi"
    return generate_synthetic_traffic_video(str(out), num_frames=30, vehicle_count=5)
