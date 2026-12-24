"""WebSocket consumer and broadcast helpers for real-time TrafficIQ events."""

import json

from asgiref.sync import async_to_sync
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.layers import get_channel_layer

TRAFFIC_GROUP = "traffic_updates"


class TrafficUpdatesConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer streaming live traffic, detection, and alert updates."""

    async def connect(self):
        await self.channel_layer.group_add(TRAFFIC_GROUP, self.channel_name)
        await self.accept()
        await self.send(
            text_data=json.dumps(
                {"type": "connection_established", "message": "Connected to TrafficIQ live stream"}
            )
        )

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(TRAFFIC_GROUP, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        if text_data:
            try:
                payload = json.loads(text_data)
                if payload.get("type") == "ping":
                    await self.send(text_data=json.dumps({"type": "pong"}))
            except json.JSONDecodeError:
                pass

    async def traffic_event(self, event):
        """Forward broadcast event to connected WebSocket client."""
        await self.send(text_data=json.dumps(event["payload"]))


def broadcast_traffic_event(event_type: str, data: dict):
    """Broadcast a real-time event to all connected WebSocket clients."""
    try:
        channel_layer = get_channel_layer()
        if channel_layer is not None:
            async_to_sync(channel_layer.group_send)(
                TRAFFIC_GROUP,
                {
                    "type": "traffic.event",
                    "payload": {"type": event_type, "data": data},
                },
            )
    except Exception:
        # Never break synchronous/background pipelines if no WS listener is active
        pass
