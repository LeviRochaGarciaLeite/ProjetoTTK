from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Animal(Base):
    __tablename__ = "animals"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("game_sessions.id"), index=True)
    egg_id: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    species: Mapped[str] = mapped_column(String, default="chick")
    animal_name: Mapped[str] = mapped_column(String, default="Galinha")
    rarity: Mapped[str] = mapped_column(String, default="COMMON")
    behavior: Mapped[str] = mapped_column(String, default="ground_peck")
    coin_value: Mapped[int] = mapped_column(Integer, default=1)
    name: Mapped[str] = mapped_column(String)
    level: Mapped[int] = mapped_column(Integer, default=1)
    xp: Mapped[int] = mapped_column(Integer, default=0)
    x: Mapped[float] = mapped_column(Float, default=960.0)
    y: Mapped[float] = mapped_column(Float, default=680.0)
    state: Mapped[str] = mapped_column(String, default="IDLE")
    is_active: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="animals")
    session = relationship("GameSession", back_populates="animals")
