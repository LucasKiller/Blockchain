from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.models.user import User
from app.schemas.user_schema import UserCreate


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, payload: UserCreate) -> User:
        if self.get_by_wallet(payload.wallet_address):
            raise ConflictError("A user with this wallet address already exists")

        user = User(
            name=payload.name,
            email=str(payload.email) if payload.email else None,
            wallet_address=payload.wallet_address,
        )
        self.db.add(user)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("User could not be created because it conflicts with existing data") from exc
        self.db.refresh(user)
        return user

    def get(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_wallet(self, wallet_address: str) -> User | None:
        return self.db.scalar(
            select(User).where(func.lower(User.wallet_address) == wallet_address.lower())
        )

