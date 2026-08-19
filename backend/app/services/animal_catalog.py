from dataclasses import dataclass


@dataclass(frozen=True)
class AnimalDefinition:
    coin_value: int
    species: str
    animal_name: str
    egg_type: str
    egg_name: str
    rarity: str
    behavior: str
    zones: tuple[str, ...]
    hatch_time: int
    visual_intensity: int
    asset_key: str
    egg_asset_key: str


COIN_HATCH_POLICY = "EXACT_ONLY"

ANIMAL_BY_COINS: dict[int, AnimalDefinition] = {
    1: AnimalDefinition(1, "chicken", "Galinha", "common", "Ovo comum", "COMMON", "ground_peck", ("LAND_ZONE",), 5, 1, "chicken", "common"),
    5: AnimalDefinition(5, "rare_chick", "Pintinho raro", "spotted", "Ovo pintadinho", "UNCOMMON", "quick_steps", ("LAND_ZONE",), 5, 1, "chick", "spotted"),
    10: AnimalDefinition(10, "duck", "Pato", "blue", "Ovo azul", "UNCOMMON", "water_seeker", ("LAND_ZONE", "WATER_ZONE"), 6, 2, "duck", "blue"),
    20: AnimalDefinition(20, "turkey", "Peru", "large", "Ovo grande", "RARE", "slow_showoff", ("LAND_ZONE",), 7, 2, "turkey", "large"),
    50: AnimalDefinition(50, "peacock", "Pavão", "shiny", "Ovo brilhante", "RARE", "tail_display", ("LAND_ZONE",), 8, 3, "peacock", "shiny"),
    100: AnimalDefinition(100, "owl", "Coruja", "lunar", "Ovo lunar", "EPIC", "perch", ("TREE_ZONE",), 9, 3, "owl", "lunar"),
    200: AnimalDefinition(200, "eagle", "Águia", "golden", "Ovo dourado", "EPIC", "flyer", ("SKY_ZONE", "TREE_ZONE"), 9, 4, "eagle", "golden"),
    500: AnimalDefinition(500, "alligator", "Jacaré", "cracked-green", "Ovo rachado verde", "MYTHIC", "water_lurker", ("WATER_ZONE",), 10, 4, "alligator", "cracked-green"),
    1000: AnimalDefinition(1000, "dinosaur", "Dinossauro", "jurassic", "Ovo jurássico", "MYTHIC", "heavy_steps", ("LAND_ZONE",), 12, 5, "dinosaur", "jurassic"),
    2000: AnimalDefinition(2000, "unicorn", "Unicórnio", "rainbow", "Ovo arco-íris", "MAGICAL", "magic_walk", ("LAND_ZONE",), 12, 5, "unicorn", "rainbow"),
    5000: AnimalDefinition(5000, "dragon", "Dragão", "fire", "Ovo de fogo", "LEGENDARY", "dragon_flight", ("LAND_ZONE", "SKY_ZONE"), 14, 6, "dragon", "fire"),
    10000: AnimalDefinition(10000, "legendary_dragon", "Dragão Lendário", "legendary", "Ovo lendário", "SUPREME", "legendary_dragon", ("LAND_ZONE", "SKY_ZONE"), 16, 8, "legendary-dragon", "legendary"),
}


class AnimalCatalog:
    def resolve(self, coins: int) -> AnimalDefinition | None:
        return ANIMAL_BY_COINS.get(coins)

    def all(self) -> list[AnimalDefinition]:
        return list(ANIMAL_BY_COINS.values())


animal_catalog = AnimalCatalog()
