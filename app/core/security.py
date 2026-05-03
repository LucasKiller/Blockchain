import hmac
import re
from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from web3 import Web3

from app.config import Settings, get_settings


TX_HASH_PATTERN = re.compile(r"^0x[a-fA-F0-9]{64}$")


def normalize_ethereum_address(value: str) -> str:
    if not isinstance(value, str) or not Web3.is_address(value):
        raise ValueError("Invalid Ethereum address")
    return Web3.to_checksum_address(value)


def is_valid_tx_hash(value: str) -> bool:
    return isinstance(value, str) and bool(TX_HASH_PATTERN.match(value))


def validate_tx_hash(value: str) -> str:
    if not is_valid_tx_hash(value):
        raise ValueError("Invalid Ethereum transaction hash")
    return value.lower()


def require_admin_api_key(
    x_admin_api_key: Annotated[str | None, Header(alias="X-Admin-API-Key")] = None,
    settings: Settings = Depends(get_settings),
) -> None:
    expected = settings.admin_api_key
    if not x_admin_api_key or not hmac.compare_digest(x_admin_api_key, expected):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin API key is required for this operation",
        )

