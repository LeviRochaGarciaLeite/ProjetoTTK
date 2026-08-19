from pydantic import BaseModel, Field


class SimulateGiftRequest(BaseModel):
    username: str = Field(default="joao", min_length=1, max_length=40)
    display_name: str = Field(default="Joao", min_length=1, max_length=60)
    gift_name: str = Field(default="Rose", min_length=1, max_length=80)
    quantity: int = Field(default=1, ge=1, le=100)
    gift_id: str | None = None
    coins: int = Field(default=0, ge=0)
    forced_rarity: str | None = None


class NormalizedGiftEvent(BaseModel):
    platform: str = "simulator"
    platform_user_id: str
    username: str
    display_name: str
    gift_name: str
    gift_id: str | None = None
    quantity: int = 1
    coins: int = 0
    forced_rarity: str | None = None
    raw_payload: dict = Field(default_factory=dict)


class GiftDefinition(BaseModel):
    key: str
    gift_id: str | None = None
    gift_name: str
    display_name: str
    impact: str
    egg_count: int
    rarity: str | None = None
    allowed_rarities: list[str] = Field(default_factory=list)
    hatch_time: int
    animation: str
    sound: str | None = None
    particle_effect: str
    visual_event: str
    spawn_type: str
    cooldown: int = 0
