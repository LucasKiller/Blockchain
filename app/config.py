from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PyChain Escrow"
    environment: str = "local"
    database_url: str = "sqlite:///./pychain_escrow.db"
    web3_provider_url: str | None = None
    escrow_receiver_address: str = Field(
        default="0x0000000000000000000000000000000000000000",
        description="Wallet that receives escrow deposits in this educational version.",
    )
    admin_api_key: str = "change-me-local-admin-key"
    required_confirmations: int = 1
    sync_interval_seconds: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

