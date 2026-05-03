from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.enums import EscrowStatus, MilestoneStatus
from app.core.exceptions import AppError, ConflictError, NotFoundError
from app.models.milestone import Milestone
from app.repositories.escrow_repository import EscrowRepository
from app.repositories.milestone_repository import MilestoneRepository
from app.schemas.milestone_schema import MilestoneCreate


class MilestoneService:
    def __init__(self, db: Session):
        self.db = db
        self.escrows = EscrowRepository(db)
        self.milestones = MilestoneRepository(db)

    def create_milestone(self, escrow_id: int, payload: MilestoneCreate) -> Milestone:
        escrow = self.escrows.get(escrow_id)
        if escrow is None:
            raise NotFoundError("Escrow was not found")
        if escrow.status in {EscrowStatus.DISPUTED, EscrowStatus.CANCELLED, EscrowStatus.COMPLETED}:
            raise AppError("Milestones cannot be added to this escrow status")

        current_total = Decimal(str(self.milestones.total_amount_for_escrow(escrow_id) or "0"))
        if current_total + payload.amount_eth > escrow.total_amount_eth:
            raise AppError("Milestones total cannot be greater than escrow total amount")

        milestone = Milestone(
            escrow_id=escrow_id,
            description=payload.description,
            amount_eth=payload.amount_eth,
        )
        self.milestones.add(milestone)
        self.db.commit()
        self.db.refresh(milestone)
        return milestone

    def list_milestones(self, escrow_id: int) -> list[Milestone]:
        if self.escrows.get(escrow_id) is None:
            raise NotFoundError("Escrow was not found")
        return self.milestones.list_by_escrow(escrow_id)

    def approve_milestone(self, milestone_id: int) -> Milestone:
        milestone = self.milestones.get(milestone_id)
        if milestone is None:
            raise NotFoundError("Milestone was not found")

        escrow = milestone.escrow
        if escrow.status == EscrowStatus.DISPUTED:
            raise AppError("Milestones cannot be approved while escrow is disputed")
        if escrow.status in {EscrowStatus.CANCELLED, EscrowStatus.COMPLETED}:
            raise AppError("Milestones cannot be approved for finalized escrows")
        if milestone.status != MilestoneStatus.PENDING:
            raise ConflictError("Only PENDING milestones can be approved")

        milestone.status = MilestoneStatus.APPROVED
        milestone.approved_at = datetime.now(timezone.utc)
        escrow.status = EscrowStatus.IN_PROGRESS
        self.db.commit()
        self.db.refresh(milestone)
        return milestone

