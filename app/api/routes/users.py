from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.security import normalize_ethereum_address
from app.database import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user_schema import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> UserRead:
    return UserRepository(db).create(payload)


@router.get("/by-wallet/{wallet_address}", response_model=UserRead)
def get_user_by_wallet(wallet_address: str, db: Session = Depends(get_db)) -> UserRead:
    try:
        normalized_wallet = normalize_ethereum_address(wallet_address)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid Ethereum address") from exc

    user = UserRepository(db).get_by_wallet(normalized_wallet)
    if user is None:
        raise NotFoundError("User was not found")
    return user


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: Session = Depends(get_db)) -> UserRead:
    user = UserRepository(db).get(user_id)
    if user is None:
        raise NotFoundError("User was not found")
    return user

