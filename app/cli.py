import time
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import typer
from rich.console import Console
from rich.table import Table

from app.config import get_settings
from app.core.exceptions import AppError
from app.core.security import normalize_ethereum_address
from app.database import SessionLocal, init_db
from app.repositories.user_repository import UserRepository
from app.schemas.escrow_schema import EscrowCreate
from app.schemas.milestone_schema import MilestoneCreate
from app.schemas.user_schema import UserCreate
from app.services.blockchain_service import BlockchainService
from app.services.escrow_service import EscrowService
from app.services.transaction_sync_service import TransactionSyncService

cli = typer.Typer(help="PyChain Escrow backend utilities.")
console = Console()


@cli.command("sync-transactions")
def sync_transactions(
    loop: bool = typer.Option(False, "--loop", help="Keep syncing until interrupted."),
    interval: int | None = typer.Option(None, "--interval", help="Seconds between sync runs."),
) -> None:
    """Verify stored pending deposit hashes and update escrow status."""
    init_db()
    settings = get_settings()
    sync_interval = interval or settings.sync_interval_seconds

    while True:
        with SessionLocal() as db:
            service = TransactionSyncService(db)
            summary = service.sync_once()
            console.print(
                f"Scanned={summary.scanned} Funded={summary.funded} "
                f"Skipped={summary.skipped} Errors={len(summary.errors or [])}"
            )
            for error in summary.errors or []:
                console.print(f"[red]{error}[/red]")

        if not loop:
            break
        time.sleep(sync_interval)


@cli.command("check-tx")
def check_tx(tx_hash: str) -> None:
    """Inspect an Ethereum transaction using the configured Web3 provider."""
    settings = get_settings()
    service = BlockchainService(settings.web3_provider_url, settings.required_confirmations)
    try:
        tx = service.get_transaction(tx_hash)
    except AppError as exc:
        raise typer.Exit(code=1) from exc

    table = Table(title="Blockchain Transaction")
    table.add_column("Field")
    table.add_column("Value")
    table.add_row("Hash", tx.tx_hash)
    table.add_row("From", tx.from_address)
    table.add_row("To", tx.to_address or "")
    table.add_row("Amount ETH", str(tx.amount_eth))
    table.add_row("Block", str(tx.block_number))
    table.add_row("Confirmations", str(tx.confirmations))
    table.add_row("Confirmed", str(tx.confirmed))
    console.print(table)


@cli.command("create-demo-data")
def create_demo_data() -> None:
    """Create demo users, an escrow and milestones for local exploration."""
    init_db()
    client_wallet = normalize_ethereum_address("0x1111111111111111111111111111111111111111")
    provider_wallet = normalize_ethereum_address("0x2222222222222222222222222222222222222222")

    with SessionLocal() as db:
        users = UserRepository(db)
        client = users.get_by_wallet(client_wallet)
        if client is None:
            client = users.create(
                UserCreate(
                    name="Demo Client",
                    email="client@example.com",
                    wallet_address=client_wallet,
                )
            )

        payload = EscrowCreate(
            client_id=client.id,
            provider_wallet_address=provider_wallet,
            description="Build a secure landing page and deploy it to staging.",
            total_amount_eth=Decimal("1.50"),
            deadline_at=datetime.now(timezone.utc) + timedelta(days=14),
            milestones=[
                MilestoneCreate(description="API contract and repository setup", amount_eth=Decimal("0.50")),
                MilestoneCreate(description="Implementation and tests", amount_eth=Decimal("0.70")),
                MilestoneCreate(description="Documentation and handoff", amount_eth=Decimal("0.30")),
            ],
        )
        escrow = EscrowService(db).create_escrow(payload)
        console.print(f"Created demo escrow #{escrow.id} for client wallet {client.wallet_address}")


if __name__ == "__main__":
    cli()

