from fastapi import APIRouter, Depends

from app.config import Settings, get_settings
from app.schemas.blockchain_schema import (
    BlockchainTransactionRead,
    NetworkInfo,
    VerifyPaymentRequest,
    VerifyPaymentResponse,
)
from app.services.blockchain_service import BlockchainService

router = APIRouter(prefix="/blockchain", tags=["Blockchain"])


def get_blockchain_service(settings: Settings = Depends(get_settings)) -> BlockchainService:
    return BlockchainService(
        provider_url=settings.web3_provider_url,
        required_confirmations=settings.required_confirmations,
    )


@router.get("/network", response_model=NetworkInfo)
def get_network(service: BlockchainService = Depends(get_blockchain_service)) -> NetworkInfo:
    return service.get_network_info()


@router.get("/tx/{tx_hash}", response_model=BlockchainTransactionRead)
def get_transaction(
    tx_hash: str,
    service: BlockchainService = Depends(get_blockchain_service),
) -> BlockchainTransactionRead:
    return service.get_transaction(tx_hash)


@router.post("/verify-payment", response_model=VerifyPaymentResponse)
def verify_payment(
    payload: VerifyPaymentRequest,
    service: BlockchainService = Depends(get_blockchain_service),
) -> VerifyPaymentResponse:
    result = service.verify_payment(
        tx_hash=payload.tx_hash,
        expected_from=payload.expected_from,
        expected_to=payload.expected_to,
        expected_amount_eth=payload.expected_amount_eth,
    )
    return VerifyPaymentResponse(
        valid=result.valid,
        errors=result.errors,
        transaction=result.transaction,
    )

