from functools import lru_cache
from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from __version__ import __version__


class LoggingSettings(BaseModel):
    log_level: Literal["debug", "info", "warning", "error", "critical"] = Field("info", description="Log level")
    format: Literal["console", "json"] = Field("console", description="Log format")


class Settings(BaseSettings):
    """환경 변수 / .env 로 설정. 중첩 필드는 `__` 로 구분한다 (예: LOGGING__LOG_LEVEL)."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )
    app_name: str = "app"
    version: str = __version__
    logging: LoggingSettings = Field(default_factory=LoggingSettings)


@lru_cache
def get_settings() -> Settings:
    return Settings()
