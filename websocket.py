from fastapi import WebSocket
from typing import Dict, List


class ConnectionManager:
    def __init__(self):
        # vendor_id -> list of websockets
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, vendor_id: str, websocket: WebSocket):
        await websocket.accept()

        if vendor_id not in self.active_connections:
            self.active_connections[vendor_id] = []

        self.active_connections[vendor_id].append(websocket)

    def disconnect(self, vendor_id: str, websocket: WebSocket):
        if vendor_id in self.active_connections:
            self.active_connections[vendor_id].remove(websocket)

    async def send_personal_message(self, vendor_id: str, message: dict):
        """
        Send message to all clients of a vendor
        """
        if vendor_id in self.active_connections:
            for connection in self.active_connections[vendor_id]:
                await connection.send_json(message)

    async def broadcast(self, message: dict):
        """
        Send message to all connected clients
        """
        for connections in self.active_connections.values():
            for connection in connections:
                await connection.send_json(message)


manager = ConnectionManager()