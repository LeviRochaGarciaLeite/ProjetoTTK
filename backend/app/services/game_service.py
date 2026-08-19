from datetime import datetime, timedelta
from random import uniform

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.animal import Animal
from app.models.discovery import Discovery
from app.models.egg import Egg
from app.models.game_event_log import GameEventLog
from app.models.game_session import GameSession
from app.models.gift_event import GiftEvent
from app.models.user import User
from app.schemas.events import GameEvent
from app.schemas.gift import GiftDefinition, NormalizedGiftEvent
from app.services.animal_catalog import AnimalDefinition, animal_catalog
from app.services.gift_mapper import GiftMapper, gift_mapper
from app.services.progression_service import XP_VALUES, progression_service
from app.services.rarity_service import RARITIES, RARITY_ORDER, RarityDefinition, rarity_service


class GameService:
    def __init__(self, mapper: GiftMapper = gift_mapper) -> None:
        self.mapper = mapper

    async def process_gift(self, db: Session, event: NormalizedGiftEvent) -> list[GameEvent]:
        session = self._get_or_create_session(db)
        user = self._get_or_create_user(db, event)
        definition = self.mapper.map(event)
        events: list[GameEvent] = []
        coin_value = event.coins if event.coins > 0 else 1

        user.last_activity = datetime.utcnow()
        user.total_gifts += event.quantity
        user.total_coins += coin_value
        session.total_gifts += event.quantity
        self._grant_xp(events, user, XP_VALUES["gift"] * event.quantity)
        animal_definition = animal_catalog.resolve(coin_value)

        db.add(
            GiftEvent(
                session_id=session.id,
                user_id=user.id,
                gift_name=event.gift_name,
                gift_id=event.gift_id,
                quantity=event.quantity,
                coins=coin_value,
                raw_payload=event.raw_payload,
            )
        )

        events.append(
            GameEvent(
                type="GIFT_RECEIVED",
                payload={
                    "user": self._user_payload(user),
                    "gift": self._gift_payload(definition, event.quantity, coin_value, animal_definition),
                },
            )
        )

        if animal_definition is None:
            events.append(
                GameEvent(
                    type="SPECIAL_EVENT",
                    payload={
                        "kind": "UNSUPPORTED_COIN_VALUE",
                        "impact": "info",
                        "user": self._user_payload(user),
                        "coins": coin_value,
                        "message": "Valor de moedas sem regra de nascimento configurada.",
                    },
                )
            )
            db.commit()
            self._log_events(db, events)
            db.commit()
            return events

        if definition.impact in {"medium", "legendary"} or animal_definition.visual_intensity >= 5:
            events.append(
                GameEvent(
                    type="SPECIAL_EVENT",
                    payload={
                        "user": self._user_payload(user),
                        "kind": "LEGENDARY_EGG" if animal_definition.coin_value == 10000 else definition.visual_event,
                        "impact": animal_definition.rarity.lower(),
                        "gift": self._gift_payload(definition, event.quantity, coin_value, animal_definition),
                        "animal_type": self._animal_definition_payload(animal_definition),
                    },
                )
            )

        created = 0
        for _ in range(definition.egg_count):
            if self._active_egg_count(db) >= get_settings().max_active_eggs:
                break
            egg = self._create_incubating_egg(db, session, user, animal_definition)
            created += 1
            self._grant_xp(events, user, XP_VALUES["egg_created"])
            events.append(
                GameEvent(
                    type="EGG_CREATED",
                    payload={
                        "user": self._user_payload(user),
                        "egg": self._egg_payload(egg),
                        "hatch_time": animal_definition.hatch_time,
                        "animal_type": self._animal_definition_payload(animal_definition),
                    },
                )
            )

        user.total_eggs += created
        session.total_eggs += created
        db.commit()
        events.extend(self.ranking_events(db))
        self._log_events(db, events)
        db.commit()
        return events

    async def hatch_due_eggs(self, db: Session) -> list[GameEvent]:
        now = datetime.utcnow()
        due_eggs = db.scalars(
            select(Egg)
            .where(Egg.status.in_(["CREATED", "INCUBATING", "HATCHING"]))
            .where(Egg.hatch_at <= now)
            .order_by(Egg.hatch_at)
            .limit(50)
        ).all()
        events: list[GameEvent] = []

        for egg in due_eggs:
            user = db.get(User, egg.owner_id)
            session = db.get(GameSession, egg.session_id)
            if user is None or session is None:
                egg.status = "REMOVED"
                continue

            egg.status = "HATCHING"
            events.append(GameEvent(type="EGG_HATCHING", payload={"egg": self._egg_payload(egg)}))
            egg.status = "HATCHED"
            egg.hatched_at = now
            events.append(GameEvent(type="EGG_HATCHED", payload={"egg": self._egg_payload(egg)}))

            animal = self._create_animal_from_egg(db, egg, user, session)
            self._record_discovery(db, user, animal)
            self._grant_xp(events, user, self._hatch_xp(animal.rarity))
            user.total_animals += 1
            session.total_animals += 1
            if animal.rarity == "RARE":
                user.rare_animals += 1
            if animal.rarity == "EPIC":
                user.epic_animals += 1
            if animal.rarity in {"LEGENDARY", "SUPREME"}:
                user.legendary_animals += 1

            events.append(
                GameEvent(
                    type="ANIMAL_CREATED",
                    payload={"user": self._user_payload(user), "animal": self._animal_payload(animal)},
                )
            )
            if animal.rarity == "SUPREME":
                events.append(
                    GameEvent(
                        type="SPECIAL_EVENT",
                        payload={
                            "kind": "LEGENDARY_BIRTH",
                            "impact": "supreme",
                            "user": self._user_payload(user),
                            "animal": self._animal_payload(animal),
                            "message": f"{user.display_name.upper()} DESPERTOU UM DRAGÃO LENDÁRIO!",
                        },
                    )
                )

        if events:
            db.commit()
            events.extend(self.ranking_events(db))
            self._log_events(db, events)
            db.commit()
        return events

    def state_sync_event(self, db: Session) -> GameEvent:
        return GameEvent(type="STATE_SYNC", payload=self.snapshot(db))

    def snapshot(self, db: Session) -> dict:
        settings = get_settings()
        rarity_priority = {rarity: index for index, rarity in enumerate(reversed(RARITY_ORDER))}
        active_eggs = db.scalars(
            select(Egg)
            .where(Egg.status.in_(["CREATED", "INCUBATING", "HATCHING"]))
            .order_by(Egg.created_at.desc())
            .limit(settings.max_active_eggs)
        ).all()
        animals = db.scalars(select(Animal).where(Animal.is_active == 1)).all()
        animals = sorted(
            animals,
            key=lambda animal: (rarity_priority.get(animal.rarity, 0), animal.created_at),
            reverse=True,
        )[: settings.max_active_animals]
        return {
            "server_time": datetime.utcnow().isoformat(),
            "eggs": [self._egg_payload(egg) for egg in active_eggs],
            "animals": [self._animal_payload(animal) for animal in animals],
            "ranking": self.rankings(db),
            "rarities": {key: self._rarity_payload(value) for key, value in RARITIES.items()},
        }

    def rankings(self, db: Session) -> dict:
        users = db.scalars(select(User)).all()
        return {
            "top_gifts": [self._ranking_payload(user, "total_gifts") for user in sorted(users, key=lambda item: item.total_gifts, reverse=True)[:10]],
            "top_xp": [self._ranking_payload(user, "xp") for user in sorted(users, key=lambda item: item.xp, reverse=True)[:10]],
            "top_animals": [self._ranking_payload(user, "total_animals") for user in sorted(users, key=lambda item: item.total_animals, reverse=True)[:10]],
            "top_legendary": [self._ranking_payload(user, "legendary_animals") for user in sorted(users, key=lambda item: item.legendary_animals, reverse=True)[:10]],
        }

    def ranking_events(self, db: Session) -> list[GameEvent]:
        return [GameEvent(type="RANKING_UPDATED", payload={"ranking": self.rankings(db)})]

    def force_hatch(self, db: Session, egg_id: str | None = None) -> None:
        query = select(Egg).where(Egg.status.in_(["CREATED", "INCUBATING", "HATCHING"]))
        if egg_id:
            query = query.where(Egg.id == egg_id)
        for egg in db.scalars(query.limit(50)).all():
            egg.hatch_at = datetime.utcnow()
        db.commit()

    def remove_animal(self, db: Session, animal_id: str) -> list[GameEvent]:
        animal = db.get(Animal, animal_id)
        if not animal:
            return []
        animal.is_active = 0
        db.commit()
        event = GameEvent(type="ANIMAL_REMOVED", payload={"animal": self._animal_payload(animal)})
        self._log_events(db, [event])
        db.commit()
        return [event]

    def reset_session(self, db: Session) -> list[GameEvent]:
        now = datetime.utcnow()
        for session in db.scalars(select(GameSession).where(GameSession.is_active.is_(True))).all():
            session.is_active = False
            session.ended_at = now
        new_session = GameSession(name=f"Live Session {now:%Y-%m-%d %H:%M}")
        db.add(new_session)
        db.commit()
        return [GameEvent(type="SESSION_UPDATED", payload={"session": {"id": new_session.id}}), self.state_sync_event(db)]

    def _create_incubating_egg(
        self,
        db: Session,
        session: GameSession,
        user: User,
        animal_definition: AnimalDefinition,
    ) -> Egg:
        egg = Egg(
            owner_id=user.id,
            session_id=session.id,
            rarity=animal_definition.rarity,
            species=animal_definition.species,
            egg_type=animal_definition.egg_type,
            coin_value=animal_definition.coin_value,
            status="INCUBATING",
            x=uniform(700, 1140),
            y=uniform(620, 790),
            incubating_at=datetime.utcnow(),
            hatch_at=datetime.utcnow() + timedelta(seconds=animal_definition.hatch_time),
        )
        db.add(egg)
        db.flush()
        return egg

    def _create_animal_from_egg(self, db: Session, egg: Egg, user: User, session: GameSession) -> Animal:
        animal = Animal(
            owner_id=user.id,
            session_id=session.id,
            egg_id=egg.id,
            species=egg.species,
            animal_name=self._animal_name_for_species(egg.species),
            rarity=egg.rarity,
            behavior=self._behavior_for_species(egg.species),
            coin_value=egg.coin_value,
            name=user.display_name,
            x=egg.x,
            y=min(egg.y + 72, 875),
            state="IDLE",
        )
        db.add(animal)
        db.flush()
        return animal

    def _record_discovery(self, db: Session, user: User, animal: Animal) -> None:
        existing = db.scalar(select(Discovery).where(Discovery.user_id == user.id, Discovery.species == animal.species))
        if not existing:
            db.add(Discovery(user_id=user.id, species=animal.species, rarity=animal.rarity))

    def _get_or_create_session(self, db: Session) -> GameSession:
        session = db.scalar(select(GameSession).where(GameSession.is_active.is_(True)))
        if session:
            return session
        session = GameSession(name="Live Session")
        db.add(session)
        db.flush()
        return session

    def _get_or_create_user(self, db: Session, event: NormalizedGiftEvent) -> User:
        user = db.scalar(select(User).where(User.platform == event.platform, User.platform_user_id == event.platform_user_id))
        if user:
            user.username = event.username
            user.display_name = event.display_name
            return user
        user = User(platform=event.platform, platform_user_id=event.platform_user_id, username=event.username, display_name=event.display_name)
        db.add(user)
        db.flush()
        return user

    def _active_egg_count(self, db: Session) -> int:
        return int(db.scalar(select(func.count()).select_from(Egg).where(Egg.status.in_(["CREATED", "INCUBATING", "HATCHING"]))) or 0)

    def _grant_xp(self, events: list[GameEvent], user: User, amount: int) -> None:
        granted, leveled = progression_service.add_xp(user, amount)
        events.append(GameEvent(type="XP_UPDATED", payload={"user": self._user_payload(user), "xp_added": granted, "next_level_xp": progression_service.next_level_xp(user.level)}))
        if leveled:
            events.append(GameEvent(type="LEVEL_UP", payload={"user": self._user_payload(user)}))

    def _hatch_xp(self, rarity: str) -> int:
        if rarity in {"LEGENDARY", "SUPREME"}:
            return XP_VALUES["legendary_discovery"]
        if rarity in {"MYTHIC", "MAGICAL"}:
            return XP_VALUES["epic_discovery"]
        if rarity == "EPIC":
            return XP_VALUES["epic_discovery"]
        if rarity == "RARE":
            return XP_VALUES["rare_discovery"]
        return XP_VALUES["egg_hatched"]

    def _log_events(self, db: Session, events: list[GameEvent]) -> None:
        for event in events:
            db.add(GameEventLog(type=event.type, payload=event.payload))

    def _user_payload(self, user: User) -> dict:
        return {"id": user.id, "username": user.username, "display_name": user.display_name, "level": user.level, "xp": user.xp, "total_gifts": user.total_gifts, "total_animals": user.total_animals}

    def _gift_payload(
        self,
        definition: GiftDefinition,
        quantity: int,
        coins: int,
        animal_definition: AnimalDefinition | None = None,
    ) -> dict:
        return {
            "name": definition.gift_name,
            "display_name": definition.display_name,
            "quantity": quantity,
            "coins": coins,
            "impact": definition.impact,
            "visual_event": definition.visual_event,
            "animation": definition.animation,
            "particle_effect": definition.particle_effect,
            "cooldown": definition.cooldown,
            "animal_type": self._animal_definition_payload(animal_definition) if animal_definition else None,
        }

    def _egg_payload(self, egg: Egg) -> dict:
        return {"id": egg.id, "owner_id": egg.owner_id, "rarity": egg.rarity, "species": egg.species, "egg_type": egg.egg_type, "coin_value": egg.coin_value, "status": egg.status, "x": egg.x, "y": egg.y, "created_at": egg.created_at.isoformat(), "hatch_at": egg.hatch_at.isoformat() if egg.hatch_at else None, "hatched_at": egg.hatched_at.isoformat() if egg.hatched_at else None}

    def _animal_payload(self, animal: Animal) -> dict:
        return {"id": animal.id, "owner_id": animal.owner_id, "species": animal.species, "animal_name": animal.animal_name, "rarity": animal.rarity, "behavior": animal.behavior, "coin_value": animal.coin_value, "name": animal.name, "level": animal.level, "xp": animal.xp, "x": animal.x, "y": animal.y, "state": animal.state, "is_active": bool(animal.is_active)}

    def _animal_definition_payload(self, animal_definition: AnimalDefinition) -> dict:
        return {
            "coin_value": animal_definition.coin_value,
            "species": animal_definition.species,
            "animal_name": animal_definition.animal_name,
            "egg_type": animal_definition.egg_type,
            "egg_name": animal_definition.egg_name,
            "rarity": animal_definition.rarity,
            "behavior": animal_definition.behavior,
            "zones": list(animal_definition.zones),
            "hatch_time": animal_definition.hatch_time,
            "visual_intensity": animal_definition.visual_intensity,
            "asset_key": animal_definition.asset_key,
            "egg_asset_key": animal_definition.egg_asset_key,
        }

    def _animal_name_for_species(self, species: str) -> str:
        for definition in animal_catalog.all():
            if definition.species == species:
                return definition.animal_name
        return "Animal"

    def _behavior_for_species(self, species: str) -> str:
        for definition in animal_catalog.all():
            if definition.species == species:
                return definition.behavior
        return "ground_peck"

    def _rarity_payload(self, rarity: RarityDefinition) -> dict:
        return {"key": rarity.key, "weight": rarity.weight, "color": rarity.color, "xp_multiplier": rarity.xp_multiplier, "species": list(rarity.species), "particle_effect": rarity.particle_effect}

    def _ranking_payload(self, user: User, field: str) -> dict:
        return {"user_id": user.id, "display_name": user.display_name, "username": user.username, "value": getattr(user, field), "level": user.level}


game_service = GameService()
