# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://yantra:yantra_dev_2026@db:5432/yantraiq"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "yantraiq_hackathon_2026_secret_key_change_in_prod"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    return Settings()

