from app.schemas.gift import NormalizedGiftEvent
from app.services.gift_mapper import GiftMapper


def test_maps_rose_to_common_egg() -> None:
    event = NormalizedGiftEvent(
        platform_user_id="sim-joao",
        username="joao",
        display_name="Joao",
        gift_name="Rose",
    )

    definition = GiftMapper().map(event)

    assert definition.key == "rose"
    assert definition.rarity == "COMMON"
    assert definition.visual_event == "ROSE_FLOWERS"
