from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class GameSession(Base):
    __tablename__ = "game_sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String, default="Live Session")
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    total_gifts: Mapped[int] = mapped_column(Integer, default=0)
    total_eggs: Mapped[int] = mapped_column(Integer, default=0)
    total_animals: Mapped[int] = mapped_column(Integer, default=0)

    gift_events = relationship("GiftEvent", back_populates="session")
    eggs = relationship("Egg", back_populates="session")
    animals = relationship("Animal", back_populates="session")
