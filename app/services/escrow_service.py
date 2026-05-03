from decimal import Decimal

from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.core.enums import EscrowStatus
from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.core.security import normalize_ethereum_address
from app.models.escrow import Escrow
from app.models.milestone import Milestone
from app.models.transaction import BlockchainTransaction
from app.repositories.escrow_repository import EscrowRepository
from app.repositories.user_repository import UserRepository
from app.schemas.escrow_schema import (
    ConfirmDepositRequest,
    EscrowCreate,
    OpenDisputeRequest,
    ResolveDisputeRequest,
)
from app.services.blockchain_service import BlockchainService


class EscrowService:
    def __init__(
        self,
        db: Session,
        blockchain_service: BlockchainService | None = None,
        settings: Settings | None = None,
    ):
        self.db = db
        self.settings = settings or get_settings()
        self.escrows = EscrowRepository(db)
        self.users = UserRepository(db)
        self.blockchain_service = blockchain_service or BlockchainService(
            self.settings.web3_provider_url,
            self.settings.required_confirmations,
        )

    def create_escrow(self, payload: EscrowCreate) -> Escrow:
        client = self.users.get(payload.client_id)
        if client is None:
            raise NotFoundError("Client user was not found")

        milestones_total = sum((item.amount_eth for item in payload.milestones), Decimal("0"))
        if milestones_total > payload.total_amount_eth:
            raise AppError("Milestones total cannot be greater than escrow total amount")

        escrow = Escrow(
            client_id=payload.client_id,
            provider_wallet_address=payload.provider_wallet_address,
            description=payload.description,
            total_amount_eth=payload.total_amount_eth,
            deadline_at=payload.deadline_at,
            status=EscrowStatus.CREATED,
        )

        try:
            self.escrows.add(escrow)
            for item in payload.milestones:
                self.db.add(
                    Milestone(
                        escrow_id=escrow.id,
                        description=item.description,
                        amount_eth=item.amount_eth,
                    )
                )
            self.db.commit()
            self.db.refresh(escrow)
            return self.escrows.get(escrow.id) or escrow
        except Exception:
            self.db.rollback()
            raise

    def list_escrows(self, skip: int = 0, limit: int = 100) -> list[Escrow]:
        return self.escrows.list(skip=skip, limit=limit)

    def get_escrow(self, escrow_id: int) -> Escrow:
        escrow = self.escrows.get(escrow_id)
        if escrow is None:
            raise NotFoundError("Escrow was not found")
        return escrow

    def confirm_deposit(self, escrow_id: int, payload: ConfirmDepositRequest) -> Escrow:
        escrow = self.get_escrow(escrow_id)
        if escrow.deposit_tx_hash:
            raise ConflictError("Deposit has already been confirmed for this escrow")
        if escrow.status != EscrowStatus.CREATED:
            raise AppError("Only CREATED escrows can confirm a deposit")

        receiver_address = normalize_ethereum_address(self.settings.escrow_receiver_address)
        verification = self.blockchain_service.verify_payment(
            tx_hash=payload.tx_hash,
            expected_from=escrow.client.wallet_address,
            expected_to=receiver_address,
            expected_amount_eth=escrow.total_amount_eth,
        )
        if not verification.valid or verification.transaction is None:
            raise AppError("Payment verification failed: " + "; ".join(verification.errors))

        tx = verification.transaction
        escrow.deposit_tx_hash = tx.tx_hash
        escrow.status = EscrowStatus.FUNDED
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
        self.db.commit()
        self.db.refresh(escrow)
        return self.get_escrow(escrow.id)

    def cancel_escrow(self, escrow_id: int) -> Escrow:
        escrow = self.get_escrow(escrow_id)
        if escrow.status in {EscrowStatus.COMPLETED, EscrowStatus.CANCELLED}:
            raise AppError("Finalized escrows cannot be cancelled")
        if escrow.status == EscrowStatus.DISPUTED:
            raise AppError("Disputed escrows must be resolved before cancellation")

        escrow.status = EscrowStatus.CANCELLED
        self.db.commit()
        self.db.refresh(escrow)
        return escrow

    def open_dispute(self, escrow_id: int, _: OpenDisputeRequest) -> Escrow:
        escrow = self.get_escrow(escrow_id)
        if escrow.status in {EscrowStatus.COMPLETED, EscrowStatus.CANCELLED}:
            raise AppError("Finalized escrows cannot be disputed")

        escrow.status = EscrowStatus.DISPUTED
        self.db.commit()
        self.db.refresh(escrow)
        return escrow

    def resolve_dispute(self, escrow_id: int, payload: ResolveDisputeRequest) -> Escrow:
        escrow = self.get_escrow(escrow_id)
        if escrow.status != EscrowStatus.DISPUTED:
            raise AppError("Only disputed escrows can be resolved")

        allowed = {
            EscrowStatus.FUNDED,
            EscrowStatus.IN_PROGRESS,
            EscrowStatus.COMPLETED,
            EscrowStatus.CANCELLED,
        }
        if payload.target_status not in allowed:
            raise AppError("Dispute target_status must be FUNDED, IN_PROGRESS, COMPLETED or CANCELLED")

        escrow.status = payload.target_status
        self.db.commit()
        self.db.refresh(escrow)
        return escrow

