"""Yjs WebSocket server for CRDT-based real-time collaboration.

Provides conflict-free concurrent editing of canvas field values and
spatial layout positions via Yjs documents synced over WebSocket.

Integrates into the existing FastAPI app as an additional WS endpoint.
"""

import logging
from typing import Dict, Set

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class YjsRoom:
    """Manages a single Yjs document room (one per canvas)."""

    def __init__(self, canvas_id: str):
        self.canvas_id = canvas_id
        self.clients: Set[WebSocket] = set()
        # Store the latest Yjs document state as raw bytes
        self.doc_state: bytes = b""

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.clients.add(ws)
        # Send current doc state to new client
        if self.doc_state:
            await ws.send_bytes(self.doc_state)
        logger.info(f"Yjs client connected to room {self.canvas_id} ({len(self.clients)} total)")

    def disconnect(self, ws: WebSocket):
        self.clients.discard(ws)
        logger.info(f"Yjs client disconnected from room {self.canvas_id} ({len(self.clients)} total)")

    async def broadcast(self, message: bytes, sender: WebSocket):
        """Broadcast Yjs sync message to all clients except sender."""
        # Update stored state with latest message
        self.doc_state = message
        disconnected = []
        for client in self.clients:
            if client != sender:
                try:
                    await client.send_bytes(message)
                except Exception as e:
                    logger.warning(f"Yjs broadcast failed in room {self.canvas_id}: {e}")
                    disconnected.append(client)
        for client in disconnected:
            self.clients.discard(client)

    @property
    def is_empty(self) -> bool:
        return len(self.clients) == 0


class YjsManager:
    """Manages all Yjs rooms (one per canvas)."""

    def __init__(self):
        self.rooms: Dict[str, YjsRoom] = {}

    def get_room(self, canvas_id: str) -> YjsRoom:
        if canvas_id not in self.rooms:
            self.rooms[canvas_id] = YjsRoom(canvas_id)
        return self.rooms[canvas_id]

    def cleanup_room(self, canvas_id: str):
        room = self.rooms.get(canvas_id)
        if room and room.is_empty:
            del self.rooms[canvas_id]
            logger.info(f"Yjs room {canvas_id} cleaned up")


yjs_manager = YjsManager()


async def yjs_websocket_handler(websocket: WebSocket, canvas_id: str):
    """Handle a Yjs WebSocket connection for a canvas room.

    This handler relays raw Yjs sync protocol messages between clients.
    Yjs handles all CRDT merge logic client-side; the server is a relay.
    """
    room = yjs_manager.get_room(canvas_id)
    await room.connect(websocket)

    try:
        while True:
            data = await websocket.receive_bytes()
            await room.broadcast(data, websocket)
    except WebSocketDisconnect:
        room.disconnect(websocket)
        yjs_manager.cleanup_room(canvas_id)
    except Exception as e:
        logger.error(f"Yjs WS error in room {canvas_id}: {e}")
        room.disconnect(websocket)
        yjs_manager.cleanup_room(canvas_id)
