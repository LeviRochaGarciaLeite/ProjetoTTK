import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import admin, live, simulation, websocket
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.database.session import SessionLocal, create_database
from app.events.websocket_manager import websocket_manager
from app.services.game_service import game_service

configure_logging()
settings = get_settings()
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    create_database()
    asyncio.create_task(incubation_loop())


async def incubation_loop() -> None:
    while True:
        await asyncio.sleep(1)
        db = SessionLocal()
        try:
            events = await game_service.hatch_due_eggs(db)
            for event in events:
                await websocket_manager.broadcast(event)
        except Exception:
            logger.exception("Incubation loop failed")
        finally:
            db.close()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "app": settings.app_name}


app.include_router(admin.router)
app.include_router(live.router)
app.include_router(simulation.router)
app.include_router(websocket.router)
