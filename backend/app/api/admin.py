from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.events.event_queue import event_queue
from app.events.websocket_manager import websocket_manager
from app.models.animal import Animal
from app.models.discovery import Discovery
from app.models.egg import Egg
from app.models.game_event_log import GameEventLog
from app.models.game_session import GameSession
from app.models.gift_event import GiftEvent
from app.models.user import User
from app.schemas.events import GameEvent
from app.services.animal_catalog import ANIMAL_BY_COINS
from app.services.game_service import game_service
from app.services.gift_mapper import GIFT_DEFINITIONS
from app.services.rarity_service import RARITIES

router = APIRouter(prefix="/admin", tags=["admin"])


class ForceHatchRequest(BaseModel):
    egg_id: str | None = None


class RemoveAnimalRequest(BaseModel):
    animal_id: str


@router.get("/state")
def get_state(db: Session = Depends(get_db)) -> dict:
    session = db.scalar(select(GameSession).where(GameSession.is_active.is_(True)))
    recent_gifts = db.scalars(select(GiftEvent).order_by(desc(GiftEvent.created_at)).limit(20)).all()
    recent_game_events = db.scalars(select(GameEventLog).order_by(desc(GameEventLog.created_at)).limit(30)).all()
    users = db.scalars(select(User).order_by(desc(User.xp)).limit(50)).all()
    animals = db.scalars(select(Animal).where(Animal.is_active == 1).order_by(desc(Animal.created_at)).limit(80)).all()
    eggs = db.scalars(select(Egg).order_by(desc(Egg.created_at)).limit(80)).all()

    return {
        "session": {
            "id": session.id if session else None,
            "total_gifts": session.total_gifts if session else 0,
            "total_eggs": session.total_eggs if session else 0,
            "total_animals": session.total_animals if session else 0,
        },
        "queue": {"size": event_queue.size, "paused": event_queue.paused},
        "counts": {
            "users": db.scalar(select(func.count()).select_from(User)) or 0,
            "eggs": db.scalar(select(func.count()).select_from(Egg)) or 0,
            "active_eggs": db.scalar(select(func.count()).select_from(Egg).where(Egg.status.in_(["CREATED", "INCUBATING", "HATCHING"]))) or 0,
            "animals": db.scalar(select(func.count()).select_from(Animal).where(Animal.is_active == 1)) or 0,
            "rare": db.scalar(select(func.count()).select_from(Animal).where(Animal.rarity == "RARE", Animal.is_active == 1)) or 0,
            "epic": db.scalar(select(func.count()).select_from(Animal).where(Animal.rarity == "EPIC", Animal.is_active == 1)) or 0,
            "legendary": db.scalar(select(func.count()).select_from(Animal).where(Animal.rarity == "LEGENDARY", Animal.is_active == 1)) or 0,
            "xp": db.scalar(select(func.sum(User.xp))) or 0,
            "discoveries": db.scalar(select(func.count()).select_from(Discovery)) or 0,
        },
        "recent_events": [
            {"id": item.id, "gift_name": item.gift_name, "quantity": item.quantity, "created_at": item.created_at.isoformat()}
            for item in recent_gifts
        ],
        "event_log": [
            {"id": item.id, "type": item.type, "created_at": item.created_at.isoformat(), "payload": item.payload}
            for item in recent_game_events
        ],
        "users": [
            {
                "id": user.id,
                "username": user.username,
                "display_name": user.display_name,
                "xp": user.xp,
                "level": user.level,
                "total_gifts": user.total_gifts,
                "total_eggs": user.total_eggs,
                "total_animals": user.total_animals,
                "legendary_animals": user.legendary_animals,
            }
            for user in users
        ],
        "eggs": [
            {
                "id": egg.id,
                "owner_id": egg.owner_id,
                "rarity": egg.rarity,
                "species": egg.species,
                "status": egg.status,
                "hatch_at": egg.hatch_at.isoformat() if egg.hatch_at else None,
            }
            for egg in eggs
        ],
        "animals": [
            {
                "id": animal.id,
                "owner_id": animal.owner_id,
                "species": animal.species,
                "rarity": animal.rarity,
                "name": animal.name,
                "level": animal.level,
                "xp": animal.xp,
                "state": animal.state,
            }
            for animal in animals
        ],
        "ranking": game_service.rankings(db),
        "gifts": {key: value.model_dump() for key, value in GIFT_DEFINITIONS.items()},
        "rarities": {key: value.__dict__ for key, value in RARITIES.items()},
        "animal_types": {
            str(coins): {
                "coin_value": definition.coin_value,
                "species": definition.species,
                "animal_name": definition.animal_name,
                "egg_type": definition.egg_type,
                "egg_name": definition.egg_name,
                "rarity": definition.rarity,
                "behavior": definition.behavior,
                "zones": list(definition.zones),
                "asset_key": definition.asset_key,
                "egg_asset_key": definition.egg_asset_key,
            }
            for coins, definition in ANIMAL_BY_COINS.items()
        },
    }


@router.post("/queue/pause")
async def pause_queue() -> dict:
    event_queue.pause()
    await websocket_manager.broadcast(GameEvent(type="SESSION_UPDATED", payload={"paused": True}))
    return {"paused": True}


@router.post("/queue/resume")
async def resume_queue() -> dict:
    event_queue.resume()
    await websocket_manager.broadcast(GameEvent(type="SESSION_UPDATED", payload={"paused": False}))
    return {"paused": False}


@router.post("/eggs/force-hatch")
async def force_hatch(request: ForceHatchRequest, db: Session = Depends(get_db)) -> dict:
    game_service.force_hatch(db, request.egg_id)
    events = await game_service.hatch_due_eggs(db)
    for event in events:
        await websocket_manager.broadcast(event)
    return {"hatched": True, "events": [event.model_dump() for event in events]}


@router.post("/animals/remove")
async def remove_animal(request: RemoveAnimalRequest, db: Session = Depends(get_db)) -> dict:
    events = game_service.remove_animal(db, request.animal_id)
    for event in events:
        await websocket_manager.broadcast(event)
    await websocket_manager.broadcast(game_service.state_sync_event(db))
    return {"removed": bool(events)}


@router.post("/session/reset")
async def reset_session(db: Session = Depends(get_db)) -> dict:
    events = game_service.reset_session(db)
    for event in events:
        await websocket_manager.broadcast(event)
    return {"reset": True}


@router.post("/state/sync")
async def sync_state(db: Session = Depends(get_db)) -> dict:
    event = game_service.state_sync_event(db)
    await websocket_manager.broadcast(event)
    return event.model_dump()
