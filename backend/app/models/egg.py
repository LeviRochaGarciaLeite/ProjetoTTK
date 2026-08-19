from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Egg(Base):
    __tablename__ = "eggs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    owner_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    session_id: Mapped[str] = mapped_column(ForeignKey("game_sessions.id"), index=True)
    rarity: Mapped[str] = mapped_column(String, default="COMMON")
    status: Mapped[str] = mapped_column(String, default="CREATED")
    species: Mapped[str] = mapped_column(String, default="chick")
    egg_type: Mapped[str] = mapped_column(String, default="common")
    coin_value: Mapped[int] = mapped_column(Integer, default=1)
    x: Mapped[float] = mapped_column(Float, default=960.0)
    y: Mapped[float] = mapped_column(Float, default=620.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    incubating_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    hatch_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    hatched_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    owner = relationship("User", back_populates="eggs")
    session = relationship("GameSession", back_populates="eggs")
