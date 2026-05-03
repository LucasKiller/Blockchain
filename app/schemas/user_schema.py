from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.security import normalize_ethereum_address


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr | None = None
    wallet_address: str

    @field_validator("wallet_address")
    @classmethod
    def validate_wallet_address(cls, value: str) -> str:
        return normalize_ethereum_address(value)


class UserRead(BaseModel):
    id: int
    name: str
    email: EmailStr | None
    wallet_address: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

