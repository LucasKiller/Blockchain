from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import EscrowStatus
from app.database import Base


class Escrow(Base):
    __tablename__ = "escrows"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    provider_wallet_address: Mapped[str] = mapped_column(String(42), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    total_amount_eth: Mapped[Decimal] = mapped_column(Numeric(precision=18, scale=8), nullable=False)
    status: Mapped[EscrowStatus] = mapped_column(
        SAEnum(
            EscrowStatus,
            name="escrow_status",
            values_callable=lambda values: [item.value for item in values],
        ),
        default=EscrowStatus.CREATED,
        nullable=False,
        index=True,
    )
    deposit_tx_hash: Mapped[str | None] = mapped_column(String(66), unique=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    deadline_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    client: Mapped["User"] = relationship(back_populates="escrows")
    milestones: Mapped[list["Milestone"]] = relationship(
        back_populates="escrow",
        cascade="all, delete-orphan",
    )
    transactions: Mapped[list["BlockchainTransaction"]] = relationship(
        back_populates="escrow",
        cascade="all, delete-orphan",
    )

