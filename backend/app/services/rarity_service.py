import random
from dataclasses import dataclass


RARITY_ORDER = ["COMMON", "UNCOMMON", "RARE", "EPIC", "MYTHIC", "MAGICAL", "LEGENDARY", "SUPREME"]


@dataclass(frozen=True)
class RarityDefinition:
    key: str
    weight: float
    color: str
    xp_multiplier: float
    species: tuple[str, ...]
    particle_effect: str


RARITIES: dict[str, RarityDefinition] = {
    "COMMON": RarityDefinition("COMMON", 70, "#ffd65a", 1.0, ("chick", "hen", "rooster"), "soft_spark"),
    "UNCOMMON": RarityDefinition("UNCOMMON", 20, "#78d284", 1.4, ("duck", "turkey", "rabbit"), "leaf_pop"),
    "RARE": RarityDefinition("RARE", 7, "#6bb7ff", 2.0, ("eagle", "peacock", "fox"), "blue_flash"),
    "EPIC": RarityDefinition("EPIC", 2.5, "#b780ff", 3.0, ("wolf", "small_dragon"), "purple_burst"),
    "MYTHIC": RarityDefinition("MYTHIC", 1.5, "#50b46b", 3.5, ("alligator", "dinosaur"), "green_shock"),
    "MAGICAL": RarityDefinition("MAGICAL", 1.0, "#ff83d8", 4.0, ("unicorn",), "magic_spark"),
    "LEGENDARY": RarityDefinition("LEGENDARY", 0.5, "#ffd24a", 5.0, ("golden_dragon", "phoenix"), "golden_explosion"),
    "SUPREME": RarityDefinition("SUPREME", 0.1, "#ff5a35", 8.0, ("legendary_dragon",), "supreme_burst"),
}


class RarityService:
    def choose(self, allowed: list[str] | None = None, forced: str | None = None) -> RarityDefinition:
        if forced:
            forced_key = self.normalize(forced)
            if forced_key in RARITIES:
                return RARITIES[forced_key]

        pool = [RARITIES[item] for item in (allowed or RARITY_ORDER) if item in RARITIES]
        total = sum(item.weight for item in pool)
        pick = random.uniform(0, total)
        cursor = 0.0
        for item in pool:
            cursor += item.weight
            if pick <= cursor:
                return item
        return pool[-1]

    def species_for(self, rarity: RarityDefinition, spawn_type: str) -> str:
        if spawn_type == "COMMON_CHICK":
            return "chick"
        return random.choice(rarity.species)

    def normalize(self, rarity: str) -> str:
        aliases = {
            "COMUM": "COMMON",
            "INCOMUM": "UNCOMMON",
            "RARO": "RARE",
            "EPICO": "EPIC",
            "ÉPICO": "EPIC",
            "LENDARIO": "LEGENDARY",
            "LENDÁRIO": "LEGENDARY",
        }
        key = rarity.strip().upper()
        return aliases.get(key, key)


rarity_service = RarityService()
