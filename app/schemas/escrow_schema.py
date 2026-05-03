from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.enums import EscrowStatus
from app.core.security import normalize_ethereum_address, validate_tx_hash
from app.schemas.milestone_schema import MilestoneCreate, MilestoneRead


class EscrowCreate(BaseModel):
    client_id: int = Field(gt=0)
    provider_wallet_address: str
    description: str = Field(min_length=1, max_length=2_000)
    total_amount_eth: Decimal = Field(gt=Decimal("0"))
    deadline_at: datetime
    milestones: list[MilestoneCreate] = Field(default_factory=list)

    @field_validator("provider_wallet_address")
    @classmethod
    def validate_provider_wallet_address(cls, value: str) -> str:
        return normalize_ethereum_address(value)


class ConfirmDepositRequest(BaseModel):
    tx_hash: str

    @field_validator("tx_hash")
    @classmethod
    def validate_hash(cls, value: str) -> str:
        return validate_tx_hash(value)


class OpenDisputeRequest(BaseModel):
    opened_by_wallet: str | None = None
    reason: str | None = Field(default=None, max_length=1_000)

    @field_validator("opened_by_wallet")
    @classmethod
    def validate_opened_by_wallet(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_ethereum_address(value)


class ResolveDisputeRequest(BaseModel):
    target_status: EscrowStatus = EscrowStatus.IN_PROGRESS
    resolution_note: str | None = Field(default=None, max_length=1_000)


class EscrowRead(BaseModel):
    id: int
    client_id: int
    provider_wallet_address: str
    description: str
    total_amount_eth: Decimal
    status: EscrowStatus
    deposit_tx_hash: str | None
    created_at: datetime
    updated_at: datetime
    deadline_at: datetime
    milestones: list[MilestoneRead] = []

    model_config = ConfigDict(from_attributes=True)

