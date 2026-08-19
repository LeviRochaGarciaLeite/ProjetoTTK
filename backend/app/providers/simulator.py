from app.schemas.gift import NormalizedGiftEvent, SimulateGiftRequest


class SimulatorProvider:
    def normalize(self, request: SimulateGiftRequest) -> NormalizedGiftEvent:
        username = request.username.strip()
        return NormalizedGiftEvent(
            platform="simulator",
            platform_user_id=f"sim-{username.lower()}",
            username=username,
            display_name=request.display_name.strip(),
            gift_name=request.gift_name.strip(),
            gift_id=request.gift_id,
            quantity=request.quantity,
            coins=request.coins,
            forced_rarity=request.forced_rarity,
            raw_payload=request.model_dump(),
        )
