from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.core.security import require_admin_api_key
from app.database import get_db
from app.schemas.escrow_schema import (
    ConfirmDepositRequest,
    EscrowCreate,
    EscrowRead,
    OpenDisputeRequest,
    ResolveDisputeRequest,
)
from app.services.blockchain_service import BlockchainService
from app.services.escrow_service import EscrowService

router = APIRouter(prefix="/escrows", tags=["Escrows"])


def get_escrow_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> EscrowService:
    blockchain_service = BlockchainService(
        settings.web3_provider_url,
        settings.required_confirmations,
    )
    return EscrowService(db, blockchain_service=blockchain_service, settings=settings)


@router.post("", response_model=EscrowRead, status_code=status.HTTP_201_CREATED)
def create_escrow(
    payload: EscrowCreate,
    service: EscrowService = Depends(get_escrow_service),
) -> EscrowRead:
    return service.create_escrow(payload)


@router.get("", response_model=list[EscrowRead])
def list_escrows(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    service: EscrowService = Depends(get_escrow_service),
) -> list[EscrowRead]:
    return service.list_escrows(skip=skip, limit=limit)


@router.get("/{escrow_id}", response_model=EscrowRead)
def get_escrow(
    escrow_id: int,
    service: EscrowService = Depends(get_escrow_service),
) -> EscrowRead:
    return service.get_escrow(escrow_id)


@router.post("/{escrow_id}/confirm-deposit", response_model=EscrowRead)
def confirm_deposit(
    escrow_id: int,
    payload: ConfirmDepositRequest,
    service: EscrowService = Depends(get_escrow_service),
) -> EscrowRead:
    return service.confirm_deposit(escrow_id, payload)


@router.post("/{escrow_id}/cancel", response_model=EscrowRead)
def cancel_escrow(
    escrow_id: int,
    service: EscrowService = Depends(get_escrow_service),
) -> EscrowRead:
    return service.cancel_escrow(escrow_id)


@router.post("/{escrow_id}/open-dispute", response_model=EscrowRead)
def open_dispute(
    escrow_id: int,
    payload: OpenDisputeRequest | None = None,
    service: EscrowService = Depends(get_escrow_service),
) -> EscrowRead:
    return service.open_dispute(escrow_id, payload or OpenDisputeRequest())


@router.post("/{escrow_id}/resolve-dispute", response_model=EscrowRead)
def resolve_dispute(
    escrow_id: int,
    payload: ResolveDisputeRequest,
    _: None = Depends(require_admin_api_key),
    service: EscrowService = Depends(get_escrow_service),
) -> EscrowRead:
    return service.resolve_dispute(escrow_id, payload)

