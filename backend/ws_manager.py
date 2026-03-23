"""WebSocket connection manager for real-time collaborative editing."""

from fastapi import WebSocket
from typing import Dict, Set, Optional
import json
import asyncio
import logging
import re
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# Heartbeat interval in seconds
HEARTBEAT_INTERVAL = 30


def sanitize_field_id(field_id: str) -> Optional[str]:
    """Validate and sanitize field_id to prevent MongoDB injection."""
    if not field_id or not isinstance(field_id, str):
        return None
    if len(field_id) > 200:
        return None
    if field_id.startswith("$") or ".." in field_id:
        return None
    if not re.match(r'^[a-zA-Z0-9_\-\.]+$', field_id):
        return None
    return field_id


class ConnectionManager:
    """Manages WebSocket connections per canvas room with field-level sync."""

    def __init__(self):
        # canvas_id -> set of WebSocket connections
        self.rooms: Dict[str, Set[WebSocket]] = {}
        # canvas_id -> { ws: { user_id, connected_at, auth_user_id } }
        self.user_info: Dict[str, Dict[WebSocket, dict]] = {}
        # Track heartbeat tasks per canvas
        self._heartbeat_tasks: Dict[str, asyncio.Task] = {}

    async def connect(
        self, websocket: WebSocket, canvas_id: str, user_id: str,
        auth_user_id: Optional[str] = None
    ) -> None:
        await websocket.accept()
        if canvas_id not in self.rooms:
            self.rooms[canvas_id] = set()
            self.user_info[canvas_id] = {}
        self.rooms[canvas_id].add(websocket)
        self.user_info[canvas_id][websocket] = {
            "user_id": user_id,
            "auth_user_id": auth_user_id,
            "connected_at": datetime.now(timezone.utc).isoformat(),
        }
        logger.info(
            f"WS connect: user={user_id} canvas={canvas_id} "
            f"total={len(self.rooms[canvas_id])}"
        )

        # Start heartbeat for this room if not already running
        if canvas_id not in self._heartbeat_tasks or self._heartbeat_tasks[canvas_id].done():
            self._heartbeat_tasks[canvas_id] = asyncio.create_task(
                self._heartbeat_loop(canvas_id)
            )

        await self._broadcast_presence(canvas_id)

    def disconnect(self, websocket: WebSocket, canvas_id: str) -> None:
        if canvas_id in self.rooms:
            self.rooms[canvas_id].discard(websocket)
            self.user_info.get(canvas_id, {}).pop(websocket, None)
            if not self.rooms[canvas_id]:
                del self.rooms[canvas_id]
                self.user_info.pop(canvas_id, None)
                # Cancel heartbeat for empty room
                task = self._heartbeat_tasks.pop(canvas_id, None)
                if task and not task.done():
                    task.cancel()
            logger.info(
                f"WS disconnect: canvas={canvas_id} "
                f"remaining={len(self.rooms.get(canvas_id, set()))}"
            )

    async def broadcast_field_update(
        self, canvas_id: str, sender: WebSocket,
        field_id: str, value, user_id: str
    ) -> None:
        """Broadcast a single field change to all other clients in the room."""
        if canvas_id not in self.rooms:
            return

        safe_field_id = sanitize_field_id(field_id)
        if safe_field_id is None:
            logger.warning(f"Rejected invalid field_id: {field_id!r}")
            return

        message = json.dumps({
            "type": "field_update",
            "field_id": safe_field_id,
            "value": value,
            "user_id": user_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        dead = []
        for ws in self.rooms[canvas_id]:
            if ws is not sender:
                try:
                    await ws.send_text(message)
                except Exception as e:
                    logger.warning(f"WS send failed in room {canvas_id}: {e}")
                    dead.append(ws)

        for ws in dead:
            self.disconnect(ws, canvas_id)

    async def broadcast_typing(
        self, canvas_id: str, sender: WebSocket,
        field_id: str, user_id: str
    ) -> None:
        """Broadcast typing indicator to all other clients."""
        if canvas_id not in self.rooms:
            return

        safe_field_id = sanitize_field_id(field_id)
        if safe_field_id is None:
            return

        message = json.dumps({
            "type": "typing",
            "field_id": safe_field_id,
            "user_id": user_id,
        })

        dead = []
        for ws in self.rooms[canvas_id]:
            if ws is not sender:
                try:
                    await ws.send_text(message)
                except Exception as e:
                    logger.warning(f"WS typing send failed in room {canvas_id}: {e}")
                    dead.append(ws)

        for ws in dead:
            self.disconnect(ws, canvas_id)

    async def _broadcast_presence(self, canvas_id: str) -> None:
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
        for ws in list(self.rooms.get(canvas_id, set())):
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)

        for ws in dead:
            self.disconnect(ws, canvas_id)

    async def _heartbeat_loop(self, canvas_id: str) -> None:
        """Send periodic ping to detect dead connections."""
        try:
            while canvas_id in self.rooms:
                await asyncio.sleep(HEARTBEAT_INTERVAL)
                if canvas_id not in self.rooms:
                    break

                dead = []
                for ws in list(self.rooms.get(canvas_id, set())):
                    try:
                        await ws.send_text(json.dumps({"type": "ping"}))
                    except Exception:
                        dead.append(ws)

                for ws in dead:
                    self.disconnect(ws, canvas_id)

                if dead:
                    await self._broadcast_presence(canvas_id)
        except asyncio.CancelledError:
            pass

    def get_online_count(self, canvas_id: str) -> int:
        return len(self.rooms.get(canvas_id, set()))


manager = ConnectionManager()
