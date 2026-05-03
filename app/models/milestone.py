from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Numeric, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import MilestoneStatus
from app.database import Base


class Milestone(Base):
    __tablename__ = "milestones"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    escrow_id: Mapped[int] = mapped_column(ForeignKey("escrows.id"), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    amount_eth: Mapped[Decimal] = mapped_column(Numeric(precision=18, scale=8), nullable=False)
    status: Mapped[MilestoneStatus] = mapped_column(
        SAEnum(
            MilestoneStatus,
            name="milestone_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        default=MilestoneStatus.PENDING,
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    escrow: Mapped["Escrow"] = relationship(back_populates="milestones")

