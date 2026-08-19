from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.events.event_queue import event_queue
from app.events.websocket_manager import websocket_manager
from app.providers.simulator import SimulatorProvider
from app.schemas.gift import SimulateGiftRequest
from app.services.game_service import game_service

router = APIRouter(prefix="/simulation", tags=["simulation"])
simulator = SimulatorProvider()


@router.post("/gift")
async def simulate_gift(request: SimulateGiftRequest, db: Session = Depends(get_db)) -> dict:
    normalized = simulator.normalize(request)
    await event_queue.put(normalized)
    events = await event_queue.process_next(lambda event: game_service.process_gift(db, event))
    for event in events:
        await websocket_manager.broadcast(event)
    return {"queued": True, "events": [event.model_dump() for event in events]}
