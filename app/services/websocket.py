from fastapi import WebSocket
from typing import Dict

class ConnectionManager:
    def __init__(self):
        # Dictionary to store active connections map -> {user_id: WebSocket}
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        """Jab koi naya user chat open karega"""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        print(f"User {user_id} connected to chat.")

    def disconnect(self, user_id: int):
        """Jab user chat close karega"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            print(f"User {user_id} disconnected.")

    async def send_personal_message(self, message: dict, receiver_id: int):
        """Sirf specific receiver ko message bhejna (agar online hai)"""
        if receiver_id in self.active_connections:
            websocket = self.active_connections[receiver_id]
            await websocket.send_json(message)

# Global instance taaki poori app me ek hi manager rahe
manager = ConnectionManager()