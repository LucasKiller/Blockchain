from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.milestone_schema import MilestoneCreate, MilestoneRead
from app.services.milestone_service import MilestoneService

router = APIRouter(tags=["Milestones"])


def get_milestone_service(db: Session = Depends(get_db)) -> MilestoneService:
    return MilestoneService(db)


@router.post(
    "/escrows/{escrow_id}/milestones",
    response_model=MilestoneRead,
    status_code=status.HTTP_201_CREATED,
)
def create_milestone(
    escrow_id: int,
    payload: MilestoneCreate,
    service: MilestoneService = Depends(get_milestone_service),
) -> MilestoneRead:
    return service.create_milestone(escrow_id, payload)


@router.get("/escrows/{escrow_id}/milestones", response_model=list[MilestoneRead])
def list_milestones(
    escrow_id: int,
    service: MilestoneService = Depends(get_milestone_service),
) -> list[MilestoneRead]:
    return service.list_milestones(escrow_id)


@router.post("/milestones/{milestone_id}/approve", response_model=MilestoneRead)
def approve_milestone(
    milestone_id: int,
    service: MilestoneService = Depends(get_milestone_service),
) -> MilestoneRead:
    return service.approve_milestone(milestone_id)

