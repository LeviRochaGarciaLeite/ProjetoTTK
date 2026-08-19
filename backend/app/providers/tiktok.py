from collections.abc import AsyncIterator

from app.providers.base import GiftProvider
from app.schemas.gift import NormalizedGiftEvent


class TikTokEventProvider(GiftProvider):
    async def connect(self) -> None:
        raise NotImplementedError("TikTok integration must be researched before implementation.")

    async def disconnect(self) -> None:
        return None

    async def events(self) -> AsyncIterator[NormalizedGiftEvent]:
        raise NotImplementedError("Do not invent TikTok events or API payloads.")
