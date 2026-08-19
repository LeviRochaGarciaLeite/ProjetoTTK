from app.schemas.gift import GiftDefinition, NormalizedGiftEvent


GIFT_DEFINITIONS: dict[str, GiftDefinition] = {
    "rose": GiftDefinition(
        key="rose",
        gift_name="Rose",
        display_name="Rosa",
        impact="small",
        egg_count=1,
        rarity="COMMON",
        allowed_rarities=["COMMON"],
        hatch_time=5,
        animation="rose_bloom",
        sound="soft_chime",
        particle_effect="rose_petals",
        visual_event="ROSE_FLOWERS",
        spawn_type="COMMON_CHICK",
        cooldown=0,
    ),
    "dino": GiftDefinition(
        key="dino",
        gift_name="Dino",
        display_name="Dino",
        impact="medium",
        egg_count=1,
        rarity=None,
        allowed_rarities=["RARE", "EPIC"],
        hatch_time=8,
        animation="dino_stomp",
        sound="stomp",
        particle_effect="dust_tracks",
        visual_event="DINO_STOMP",
        spawn_type="RARE_ANIMAL",
        cooldown=2,
    ),
    "galaxy": GiftDefinition(
        key="galaxy",
        gift_name="Galaxy",
        display_name="Galaxy",
        impact="legendary",
        egg_count=1,
        rarity="LEGENDARY",
        allowed_rarities=["LEGENDARY"],
        hatch_time=12,
        animation="galaxy_sky",
        sound="cosmic_rise",
        particle_effect="stars",
        visual_event="GALAXY_SKY",
        spawn_type="LEGENDARY_ANIMAL",
        cooldown=5,
    ),
}


class GiftMapper:
    def map(self, gift_event: NormalizedGiftEvent) -> GiftDefinition:
        key = gift_event.gift_name.strip().lower()
        if key not in GIFT_DEFINITIONS:
            key = "rose"
        return GIFT_DEFINITIONS[key]


gift_mapper = GiftMapper()
