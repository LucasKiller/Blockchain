from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.core.security import normalize_ethereum_address, validate_tx_hash


class NetworkInfo(BaseModel):
    connected: bool
    chain_id: int | None
    latest_block: int | None
    provider_url_configured: bool


class BlockchainTransactionRead(BaseModel):
    tx_hash: str
    from_address: str
    to_address: str | None
    amount_eth: Decimal
    block_number: int | None
    confirmed: bool
    confirmations: int


class VerifyPaymentRequest(BaseModel):
    tx_hash: str
    expected_from: str
    expected_to: str
    expected_amount_eth: Decimal = Field(gt=Decimal("0"))

    @field_validator("tx_hash")
    @classmethod
    def validate_hash(cls, value: str) -> str:
        return validate_tx_hash(value)

    @field_validator("expected_from", "expected_to")
    @classmethod
    def validate_address(cls, value: str) -> str:
        return normalize_ethereum_address(value)


class VerifyPaymentResponse(BaseModel):
    valid: bool
    errors: list[str]
    transaction: BlockchainTransactionRead | None = None

