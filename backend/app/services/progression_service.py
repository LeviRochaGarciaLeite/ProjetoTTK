from app.models.user import User


XP_VALUES = {
    "gift": 10,
    "egg_created": 8,
    "egg_hatched": 15,
    "discovery": 25,
    "rare_discovery": 60,
    "epic_discovery": 120,
    "legendary_discovery": 250,
}


class ProgressionService:
    def add_xp(self, user: User, amount: int) -> tuple[int, bool]:
        previous = user.level
        user.xp += amount
        user.level = self.level_for_xp(user.xp)
        return amount, user.level > previous

    def level_for_xp(self, xp: int) -> int:
        level = 1
        threshold = 100
        remaining = xp
        while remaining >= threshold:
            remaining -= threshold
            level += 1
            threshold = int(threshold * 1.45)
        return level

    def next_level_xp(self, level: int) -> int:
        total = 0
        threshold = 100
        for _ in range(1, level):
            total += threshold
            threshold = int(threshold * 1.45)
        return total + threshold


progression_service = ProgressionService()
