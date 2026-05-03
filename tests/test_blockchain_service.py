from decimal import Decimal

import pytest
from web3.exceptions import TransactionNotFound

from app.services.blockchain_service import BlockchainService
from tests.helpers import CLIENT_WALLET, RECEIVER_WALLET

TX_HASH = "0x" + "a" * 64


class FakeEth:
    def __init__(self, tx=None, receipt=None, latest_block=15):
        self.tx = tx
        self.receipt = receipt
        self.block_number = latest_block
        self.chain_id = 11155111

    def get_transaction(self, tx_hash):
        if self.tx is None:
            raise TransactionNotFound("missing transaction")
        return self.tx

    def get_transaction_receipt(self, tx_hash):
        if self.receipt is None:
            raise TransactionNotFound("missing receipt")
        return self.receipt


class FakeWeb3:
    def __init__(self, tx=None, receipt=None, latest_block=15):
        self.eth = FakeEth(tx=tx, receipt=receipt, latest_block=latest_block)

    def is_connected(self):
        return True


def _service(value_eth="1.5", receipt=None, latest_block=15):
    value_wei = BlockchainService.eth_to_wei(Decimal(value_eth))
    tx = {
        "hash": TX_HASH,
        "from": CLIENT_WALLET,
        "to": RECEIVER_WALLET,
        "value": value_wei,
        "blockNumber": 10,
    }
    receipt = receipt if receipt is not None else {"status": 1, "blockNumber": 10}
    return BlockchainService(
        required_confirmations=2,
        web3_client=FakeWeb3(tx=tx, receipt=receipt, latest_block=latest_block),
    )


def test_verify_valid_transaction():
    service = _service()

    result = service.verify_payment(TX_HASH, CLIENT_WALLET, RECEIVER_WALLET, Decimal("1.5"))

    assert result.valid is True
    assert result.errors == []
    assert result.transaction is not None
    assert result.transaction.confirmed is True


def test_verify_transaction_with_incorrect_value():
    service = _service(value_eth="1.0")

    result = service.verify_payment(TX_HASH, CLIENT_WALLET, RECEIVER_WALLET, Decimal("1.5"))

    assert result.valid is False
    assert any("amount" in error for error in result.errors)


def test_verify_transaction_not_confirmed():
    service = _service(latest_block=10)

    result = service.verify_payment(TX_HASH, CLIENT_WALLET, RECEIVER_WALLET, Decimal("1.5"))

    assert result.valid is False
    assert any("not confirmed" in error for error in result.errors)


def test_get_missing_transaction_raises_not_found():
    service = BlockchainService(web3_client=FakeWeb3(tx=None, receipt=None))

    with pytest.raises(Exception) as exc:
        service.get_transaction(TX_HASH)

    assert "not found" in str(exc.value).lower()

