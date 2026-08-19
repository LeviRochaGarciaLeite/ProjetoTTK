import asyncio
from collections.abc import Awaitable, Callable

from app.core.config import get_settings
from app.schemas.gift import NormalizedGiftEvent


class EventQueue:
    def __init__(self) -> None:
        self._queue: asyncio.Queue[NormalizedGiftEvent] = asyncio.Queue(
            maxsize=get_settings().max_event_queue
        )
        self._paused = False

    async def put(self, event: NormalizedGiftEvent) -> None:
        await self._queue.put(event)

    async def process_next(
        self,
        handler: Callable[[NormalizedGiftEvent], Awaitable[list]],
    ) -> list:
        if self._paused:
            return []
        event = await self._queue.get()
        try:
            return await handler(event)
        finally:
            self._queue.task_done()

    def pause(self) -> None:
        self._paused = True

    def resume(self) -> None:
        self._paused = False

    @property
    def size(self) -> int:
        return self._queue.qsize()

    @property
    def paused(self) -> bool:
        return self._paused


event_queue = EventQueue()
