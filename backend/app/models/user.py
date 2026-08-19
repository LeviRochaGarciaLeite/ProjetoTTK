from datetime import datetime
from uuid import uuid4

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    platform: Mapped[str] = mapped_column(String, default="simulator", index=True)
    platform_user_id: Mapped[str] = mapped_column(String, index=True)
    username: Mapped[str] = mapped_column(String, index=True)
    display_name: Mapped[str] = mapped_column(String)
    first_seen: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_activity: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    total_gifts: Mapped[int] = mapped_column(Integer, default=0)
    total_coins: Mapped[int] = mapped_column(Integer, default=0)
    total_eggs: Mapped[int] = mapped_column(Integer, default=0)
    total_animals: Mapped[int] = mapped_column(Integer, default=0)
    rare_animals: Mapped[int] = mapped_column(Integer, default=0)
    epic_animals: Mapped[int] = mapped_column(Integer, default=0)
    legendary_animals: Mapped[int] = mapped_column(Integer, default=0)
    xp: Mapped[int] = mapped_column(Integer, default=0)
    level: Mapped[int] = mapped_column(Integer, default=1)

    eggs = relationship("Egg", back_populates="owner")
    animals = relationship("Animal", back_populates="owner")
    gift_events = relationship("GiftEvent", back_populates="user")
    discoveries = relationship("Discovery", back_populates="user")
