from functools import lru_cache
from pathlib import Path
from typing import Literal, List

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", case_sensitive=False, extra="ignore"
    )
    app_name: str
    app_env: Literal["development", "production"] = "development"
    debug: bool = False
    allowed_hosts: List[str] = ["*"]
    secret_key: SecretStr

    ########################################
    # AUTH / JWT
    ########################################
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    jwt_algorithm: str = "HS256"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
