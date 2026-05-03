from fastapi import FastAPI

from app.api.routes import blockchain, escrows, milestones, users
from app.config import get_settings
from app.core.exceptions import register_exception_handlers


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Blockchain escrow API in Python using FastAPI, SQLAlchemy and Web3.py.",
)

register_exception_handlers(app)
app.include_router(users.router)
app.include_router(escrows.router)
app.include_router(milestones.router)
app.include_router(blockchain.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}

