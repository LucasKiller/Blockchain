from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.core.enums import EscrowStatus
from app.core.exceptions import AppError
from app.core.security import normalize_ethereum_address
from app.models.escrow import Escrow
from app.models.transaction import BlockchainTransaction
from app.services.blockchain_service import BlockchainService


@dataclass(slots=True)
class SyncSummary:
    scanned: int = 0
    funded: int = 0
    skipped: int = 0
    errors: list[str] | None = None


class TransactionSyncService:
    def __init__(
        self,
        db: Session,
        blockchain_service: BlockchainService | None = None,
        settings: Settings | None = None,
    ):
        self.db = db
        self.settings = settings or get_settings()
        self.blockchain_service = blockchain_service or BlockchainService(
            self.settings.web3_provider_url,
            self.settings.required_confirmations,
        )

    def sync_once(self) -> SyncSummary:
        summary = SyncSummary(errors=[])
        receiver_address = normalize_ethereum_address(self.settings.escrow_receiver_address)
        pending_escrows = list(
            self.db.scalars(
                select(Escrow).where(
                    Escrow.deposit_tx_hash.is_not(None),
                    Escrow.status == EscrowStatus.CREATED,
                )
            )
        )

        for escrow in pending_escrows:
            summary.scanned += 1
            try:
                verification = self.blockchain_service.verify_payment(
                    tx_hash=escrow.deposit_tx_hash or "",
                    expected_from=escrow.client.wallet_address,
                    expected_to=receiver_address,
                    expected_amount_eth=escrow.total_amount_eth,
                )
                if not verification.valid or verification.transaction is None:
                    summary.skipped += 1
                    continue

                tx = verification.transaction
                escrow.status = EscrowStatus.FUNDED
                if not self._transaction_exists(tx.tx_hash):
                    self.db.add(
                        BlockchainTransaction(
                            escrow_id=escrow.id,
                            tx_hash=tx.tx_hash,
                            from_address=tx.from_address,
                            to_address=tx.to_address or receiver_address,
                            amount_eth=tx.amount_eth,
                            block_number=tx.block_number,
                            confirmed=tx.confirmed,
                        )
                    )
                summary.funded += 1
            except AppError as exc:
                summary.errors.append(str(exc))
                summary.skipped += 1

        self.db.commit()
        return summary

    def _transaction_exists(self, tx_hash: str) -> bool:
        return (
            self.db.scalar(
                select(BlockchainTransaction.id).where(BlockchainTransaction.tx_hash == tx_hash)
            )
            is not None
        )

