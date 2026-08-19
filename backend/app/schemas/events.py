from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


GameEventType = Literal[
    "GIFT_RECEIVED",
    "EGG_CREATED",
    "EGG_UPDATED",
    "EGG_HATCHING",
    "EGG_HATCHED",
    "ANIMAL_CREATED",
    "ANIMAL_UPDATED",
    "ANIMAL_REMOVED",
    "XP_UPDATED",
    "LEVEL_UP",
    "SPECIAL_EVENT",
    "RANKING_UPDATED",
    "STATE_SYNC",
    "SESSION_UPDATED",
]


class GameEvent(BaseModel):
    type: GameEventType
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    payload: dict[str, Any]
