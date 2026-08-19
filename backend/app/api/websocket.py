from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.database.session import SessionLocal
from app.events.websocket_manager import websocket_manager
from app.services.game_service import game_service

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/live")
async def live_websocket(websocket: WebSocket) -> None:
    await websocket_manager.connect(websocket)
    db = SessionLocal()
    try:
        await websocket.send_text(game_service.state_sync_event(db).model_dump_json())
    finally:
        db.close()
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        websocket_manager.disconnect(websocket)
