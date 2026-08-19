from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Galinheiro da Live"
    environment: str = "development"
    database_url: str = "sqlite:///./galinheiro.db"
    cors_origins: str = "http://localhost:3000,http://localhost:5173"
    max_active_animals: int = 80
    max_active_eggs: int = 40
    max_particles: int = 300
    max_visible_names: int = 50
    max_event_queue: int = 500

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
