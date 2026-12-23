"""WebSocket URL routing for TrafficIQ real-time updates."""
from apps.core.consumers import TrafficUpdatesConsumer
from django.urls import re_path

websocket_urlpatterns = [
    re_path(r"^ws/traffic/$", TrafficUpdatesConsumer.as_asgi()),
]
