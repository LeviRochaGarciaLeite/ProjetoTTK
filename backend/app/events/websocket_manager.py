import json

from fastapi import WebSocket

from app.schemas.events import GameEvent


class WebSocketManager:
    def __init__(self) -> None:
        self.active_connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)

    async def broadcast(self, event: GameEvent) -> None:
        stale: list[WebSocket] = []
        message = json.dumps(event.model_dump())
        for websocket in self.active_connections:
            try:
                await websocket.send_text(message)
            except RuntimeError:
                stale.append(websocket)
        for websocket in stale:
            self.disconnect(websocket)


websocket_manager = WebSocketManager()
