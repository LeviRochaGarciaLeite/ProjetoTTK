from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.game_service import game_service

router = APIRouter(prefix="/live", tags=["live"])


@router.get("/state")
def live_state(db: Session = Depends(get_db)) -> dict:
    return game_service.snapshot(db)
