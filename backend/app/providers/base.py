from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from app.schemas.gift import NormalizedGiftEvent


class GiftProvider(ABC):
    @abstractmethod
    async def connect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def disconnect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def events(self) -> AsyncIterator[NormalizedGiftEvent]:
        raise NotImplementedError
