from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.milestone import Milestone


class MilestoneRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, milestone_id: int) -> Milestone | None:
        return self.db.scalar(
            select(Milestone)
            .options(selectinload(Milestone.escrow))
            .where(Milestone.id == milestone_id)
        )

    def list_by_escrow(self, escrow_id: int) -> list[Milestone]:
        return list(
            self.db.scalars(
                select(Milestone)
                .where(Milestone.escrow_id == escrow_id)
                .order_by(Milestone.id.asc())
            )
        )

    def total_amount_for_escrow(self, escrow_id: int):
        return self.db.scalar(
            select(func.coalesce(func.sum(Milestone.amount_eth), 0)).where(
                Milestone.escrow_id == escrow_id
            )
        )

    def add(self, milestone: Milestone) -> Milestone:
        self.db.add(milestone)
        self.db.flush()
        return milestone

