from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.escrow import Escrow


class EscrowRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, escrow_id: int) -> Escrow | None:
        return self.db.scalar(
            select(Escrow)
            .options(selectinload(Escrow.milestones), selectinload(Escrow.client))
            .where(Escrow.id == escrow_id)
        )

    def list(self, skip: int = 0, limit: int = 100) -> list[Escrow]:
        return list(
            self.db.scalars(
                select(Escrow)
                .options(selectinload(Escrow.milestones))
                .order_by(Escrow.created_at.desc(), Escrow.id.desc())
                .offset(skip)
                .limit(limit)
            )
        )

    def add(self, escrow: Escrow) -> Escrow:
        self.db.add(escrow)
        self.db.flush()
        return escrow

