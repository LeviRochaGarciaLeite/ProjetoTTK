from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_database() -> None:
    from app.models import animal, discovery, egg, game_event_log, game_session, gift_event, user  # noqa: F401
    from app.database.base import Base

    Base.metadata.create_all(bind=engine)
    run_lightweight_migrations()


def run_lightweight_migrations() -> None:
    if not settings.database_url.startswith("sqlite"):
        return

    migrations = {
        "users": {
            "last_activity": "DATETIME",
            "rare_animals": "INTEGER DEFAULT 0",
            "epic_animals": "INTEGER DEFAULT 0",
            "legendary_animals": "INTEGER DEFAULT 0",
        },
        "eggs": {
            "species": "VARCHAR DEFAULT 'chick'",
            "egg_type": "VARCHAR DEFAULT 'common'",
            "coin_value": "INTEGER DEFAULT 1",
            "x": "FLOAT DEFAULT 960.0",
            "y": "FLOAT DEFAULT 620.0",
            "incubating_at": "DATETIME",
        },
        "animals": {
            "animal_name": "VARCHAR DEFAULT 'Galinha'",
            "behavior": "VARCHAR DEFAULT 'ground_peck'",
            "coin_value": "INTEGER DEFAULT 1",
            "x": "FLOAT DEFAULT 960.0",
            "y": "FLOAT DEFAULT 680.0",
            "state": "VARCHAR DEFAULT 'IDLE'",
            "is_active": "INTEGER DEFAULT 1",
        },
    }

    with engine.begin() as connection:
        for table, columns in migrations.items():
            existing = {row[1] for row in connection.exec_driver_sql(f"PRAGMA table_info({table})")}
            for column, ddl in columns.items():
                if column not in existing:
                    connection.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")
