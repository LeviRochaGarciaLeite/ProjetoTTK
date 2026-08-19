import asyncio

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.database.base import Base
from app.models import animal, discovery, egg, game_event_log, game_session, gift_event, user  # noqa: F401
from app.models.animal import Animal
from app.models.egg import Egg
from app.schemas.gift import NormalizedGiftEvent
from app.services.animal_catalog import animal_catalog
from app.services.game_service import GameService
from app.services.progression_service import ProgressionService
from app.services.rarity_service import RarityService


def test_forced_rarity_is_respected() -> None:
    rarity = RarityService().choose(forced="LEGENDARY")

    assert rarity.key == "LEGENDARY"


def test_coin_catalog_uses_exact_values() -> None:
    assert animal_catalog.resolve(1).species == "chicken"  # type: ignore[union-attr]
    assert animal_catalog.resolve(500).species == "alligator"  # type: ignore[union-attr]
    assert animal_catalog.resolve(10000).species == "legendary_dragon"  # type: ignore[union-attr]
    assert animal_catalog.resolve(25) is None


def test_level_increases_with_xp() -> None:
    service = ProgressionService()

    assert service.level_for_xp(0) == 1
    assert service.level_for_xp(100) == 2
    assert service.level_for_xp(260) >= 3


def test_rose_creates_incubating_egg_then_hatches_animal() -> None:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    service = GameService()

    events = asyncio.run(
        service.process_gift(
            db,
            NormalizedGiftEvent(
                platform_user_id="sim-joao",
                username="joao",
                display_name="Joao",
                gift_name="Rose",
            ),
        )
    )

    egg_row = db.scalar(select(Egg))
    assert egg_row is not None
    assert egg_row.status == "INCUBATING"
    assert any(event.type == "EGG_CREATED" for event in events)

    service.force_hatch(db, egg_row.id)
    hatch_events = asyncio.run(service.hatch_due_eggs(db))

    animal_row = db.scalar(select(Animal))
    assert animal_row is not None
    assert animal_row.name == "Joao"
    assert any(event.type == "ANIMAL_CREATED" for event in hatch_events)
