import asyncio
import sys
from pathlib import Path
from time import perf_counter

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.database.base import Base  # noqa: E402
from app.models import animal, discovery, egg, game_event_log, game_session, gift_event, user  # noqa: F401, E402
from app.models.egg import Egg  # noqa: E402
from app.schemas.gift import NormalizedGiftEvent  # noqa: E402
from app.services.game_service import GameService  # noqa: E402


async def run(total: int = 1000) -> None:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    service = GameService()
    gifts = ["Rose", "Dino", "Galaxy"]
    started = perf_counter()

    for index in range(total):
        await service.process_gift(
            db,
            NormalizedGiftEvent(
                platform_user_id=f"sim-user-{index % 60}",
                username=f"user{index % 60}",
                display_name=f"User {index % 60}",
                gift_name=gifts[index % len(gifts)],
                quantity=1,
            ),
        )

    for row in db.scalars(select(Egg)).all():
        row.hatch_at = row.created_at
    db.commit()
    await service.hatch_due_eggs(db)
    elapsed = perf_counter() - started
    print(f"events={total} elapsed={elapsed:.2f}s eggs={len(db.scalars(select(Egg)).all())}")


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    asyncio.run(run(count))
