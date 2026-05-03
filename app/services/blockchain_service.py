from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from web3 import Web3
from web3.exceptions import TransactionNotFound

from app.core.exceptions import BlockchainProviderError, NotFoundError
from app.core.security import normalize_ethereum_address, validate_tx_hash


@dataclass(slots=True)
class BlockchainTransactionDetails:
    tx_hash: str
    from_address: str
    to_address: str | None
    amount_eth: Decimal
    value_wei: int
    block_number: int | None
    confirmed: bool
    confirmations: int


@dataclass(slots=True)
class PaymentVerificationResult:
    valid: bool
    errors: list[str]
    transaction: BlockchainTransactionDetails | None


class BlockchainService:
    def __init__(
        self,
        provider_url: str | None = None,
        required_confirmations: int = 1,
        web3_client: Web3 | None = None,
    ):
        self.provider_url = provider_url
        self.required_confirmations = required_confirmations
        self.web3 = web3_client
        if self.web3 is None and provider_url:
            self.web3 = Web3(Web3.HTTPProvider(provider_url))

    @staticmethod
    def is_valid_address(value: str) -> bool:
        return Web3.is_address(value)

    @staticmethod
    def eth_to_wei(amount_eth: Decimal | str | int | float) -> int:
        return int(Web3.to_wei(str(amount_eth), "ether"))

    @staticmethod
    def wei_to_eth(amount_wei: int) -> Decimal:
        return Decimal(str(Web3.from_wei(int(amount_wei), "ether")))

    def get_network_info(self) -> dict[str, int | bool | None]:
        if self.web3 is None:
            return {
                "connected": False,
                "chain_id": None,
                "latest_block": None,
                "provider_url_configured": False,
            }

        connected = bool(self.web3.is_connected())
        return {
            "connected": connected,
            "chain_id": int(self.web3.eth.chain_id) if connected else None,
            "latest_block": int(self.web3.eth.block_number) if connected else None,
            "provider_url_configured": bool(self.provider_url),
        }

    def get_transaction(self, tx_hash: str) -> BlockchainTransactionDetails:
        normalized_hash = validate_tx_hash(tx_hash)
        if self.web3 is None:
            raise BlockchainProviderError("WEB3_PROVIDER_URL is not configured")

        try:
            tx = self.web3.eth.get_transaction(normalized_hash)
        except (TransactionNotFound, ValueError) as exc:
            raise NotFoundError("Transaction was not found on the configured network") from exc

        receipt = None
        try:
            receipt = self.web3.eth.get_transaction_receipt(normalized_hash)
        except (TransactionNotFound, ValueError):
            receipt = None

        block_number = self._read(receipt, "blockNumber") if receipt else self._read(tx, "blockNumber")
        confirmations = self._confirmations(block_number)
        receipt_status = self._read(receipt, "status") if receipt else None
        confirmed = bool(receipt and receipt_status == 1 and confirmations >= self.required_confirmations)
        value_wei = int(self._read(tx, "value") or 0)

        return BlockchainTransactionDetails(
            tx_hash=normalized_hash,
            from_address=Web3.to_checksum_address(self._read(tx, "from")),
            to_address=Web3.to_checksum_address(self._read(tx, "to")) if self._read(tx, "to") else None,
            amount_eth=self.wei_to_eth(value_wei),
            value_wei=value_wei,
            block_number=int(block_number) if block_number is not None else None,
            confirmed=confirmed,
            confirmations=confirmations,
        )

    def verify_payment(
        self,
        tx_hash: str,
        expected_from: str,
        expected_to: str,
        expected_amount_eth: Decimal,
    ) -> PaymentVerificationResult:
        transaction = self.get_transaction(tx_hash)
        expected_from = normalize_ethereum_address(expected_from)
        expected_to = normalize_ethereum_address(expected_to)
        expected_wei = self.eth_to_wei(expected_amount_eth)

        errors: list[str] = []
        if transaction.from_address.lower() != expected_from.lower():
            errors.append("Sender address does not match expected_from")
        if not transaction.to_address or transaction.to_address.lower() != expected_to.lower():
            errors.append("Recipient address does not match expected_to")
        if transaction.value_wei != expected_wei:
            errors.append("Transferred amount does not match expected_amount_eth")
        if not transaction.confirmed:
            errors.append("Transaction is not confirmed yet")

        return PaymentVerificationResult(
            valid=not errors,
            errors=errors,
            transaction=transaction,
        )

    def _confirmations(self, block_number: int | None) -> int:
        if self.web3 is None or block_number is None:
            return 0
        latest_block = int(self.web3.eth.block_number)
        return max(latest_block - int(block_number) + 1, 0)

    @staticmethod
    def _read(obj: Any, key: str) -> Any:
        if obj is None:
            return None
        if isinstance(obj, dict):
            return obj.get(key)
        return getattr(obj, key, None)

