"""WebSocket connection manager for real-time collaborative editing."""

from fastapi import WebSocket
from typing import Dict, Set
import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections per canvas room with field-level sync."""

    def __init__(self):
        # canvas_id -> set of WebSocket connections
        self.rooms: Dict[str, Set[WebSocket]] = {}
        # canvas_id -> { ws: { user_id, connected_at } }
        self.user_info: Dict[str, Dict[WebSocket, dict]] = {}

    async def connect(self, websocket: WebSocket, canvas_id: str, user_id: str):
        await websocket.accept()
        if canvas_id not in self.rooms:
            self.rooms[canvas_id] = set()
            self.user_info[canvas_id] = {}
        self.rooms[canvas_id].add(websocket)
        self.user_info[canvas_id][websocket] = {
            "user_id": user_id,
            "connected_at": datetime.now(timezone.utc).isoformat()
        }
        logger.info(f"WS connect: user={user_id} canvas={canvas_id} total={len(self.rooms[canvas_id])}")

        # Notify all clients in the room about updated user count
        await self._broadcast_presence(canvas_id)

    def disconnect(self, websocket: WebSocket, canvas_id: str):
        if canvas_id in self.rooms:
            self.rooms[canvas_id].discard(websocket)
            self.user_info.get(canvas_id, {}).pop(websocket, None)
            if not self.rooms[canvas_id]:
                del self.rooms[canvas_id]
                self.user_info.pop(canvas_id, None)
            logger.info(f"WS disconnect: canvas={canvas_id} remaining={len(self.rooms.get(canvas_id, set()))}")

    async def broadcast_field_update(self, canvas_id: str, sender: WebSocket, field_id: str, value, user_id: str):
        """Broadcast a single field change to all other clients in the room."""
        if canvas_id not in self.rooms:
            return

        message = json.dumps({
            "type": "field_update",
            "field_id": field_id,
            "value": value,
            "user_id": user_id,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        dead = []
        for ws in self.rooms[canvas_id]:
            if ws is not sender:
                try:
                    await ws.send_text(message)
                except Exception:
                    dead.append(ws)

        for ws in dead:
            self.disconnect(ws, canvas_id)

    async def broadcast_typing(self, canvas_id: str, sender: WebSocket, field_id: str, user_id: str):
        """Broadcast typing indicator to all other clients."""
        if canvas_id not in self.rooms:
            return

        message = json.dumps({
            "type": "typing",
            "field_id": field_id,
            "user_id": user_id,
        })

        dead = []
        for ws in self.rooms[canvas_id]:
            if ws is not sender:
                try:
                    await ws.send_text(message)
                except Exception:
                    dead.append(ws)

        for ws in dead:
            self.disconnect(ws, canvas_id)

    async def _broadcast_presence(self, canvas_id: str):
        """Broadcast online user count and list to all clients in the room."""
        if canvas_id not in self.rooms:
            return

        users = [
            info["user_id"]
            for info in self.user_info.get(canvas_id, {}).values()
        ]
        message = json.dumps({
            "type": "presence",
            "online_count": len(self.rooms[canvas_id]),
            "users": users,
        })

        dead = []
        # Copy the set to avoid "Set changed size during iteration" error
        for ws in list(self.rooms.get(canvas_id, set())):
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)

        for ws in dead:
            self.disconnect(ws, canvas_id)

    def get_online_count(self, canvas_id: str) -> int:
        return len(self.rooms.get(canvas_id, set()))


manager = ConnectionManager()
