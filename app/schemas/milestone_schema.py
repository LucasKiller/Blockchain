from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import MilestoneStatus


class MilestoneCreate(BaseModel):
    description: str = Field(min_length=1, max_length=500)
    amount_eth: Decimal = Field(gt=Decimal("0"))


class MilestoneRead(BaseModel):
    id: int
    escrow_id: int
    description: str
    amount_eth: Decimal
    status: MilestoneStatus
    created_at: datetime
    approved_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

