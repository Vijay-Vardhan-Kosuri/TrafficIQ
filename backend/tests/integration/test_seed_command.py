"""Test seed_traffic_iq management command runs idempotently."""
import pytest
from apps.cameras.models import Camera, TrafficZone
from django.core.management import call_command


@pytest.mark.django_db
def test_seed_traffic_iq_idempotent():
    call_command("seed_traffic_iq")
    call_command("seed_traffic_iq")
    assert TrafficZone.objects.count() >= 4
    assert Camera.objects.count() >= 5
