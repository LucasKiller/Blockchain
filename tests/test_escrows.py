from datetime import datetime, timedelta, timezone

from tests.helpers import CLIENT_WALLET, PROVIDER_WALLET, create_escrow, create_user


def _escrow_payload(client_id: int, amount: str = "1.0", provider_wallet: str = PROVIDER_WALLET) -> dict:
    return {
        "client_id": client_id,
        "provider_wallet_address": provider_wallet,
        "description": "Deliver a backend service",
        "total_amount_eth": amount,
        "deadline_at": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
    }


def test_create_valid_escrow(client):
    user = create_user(client, CLIENT_WALLET)

    response = client.post("/escrows", json=_escrow_payload(user["id"]))

    assert response.status_code == 201
    assert response.json()["status"] == "CREATED"
    assert response.json()["provider_wallet_address"].lower() == PROVIDER_WALLET.lower()


def test_create_escrow_rejects_zero_amount(client):
    user = create_user(client)

    response = client.post("/escrows", json=_escrow_payload(user["id"], amount="0"))

    assert response.status_code == 422


def test_create_escrow_rejects_invalid_provider_wallet(client):
    user = create_user(client)

    response = client.post("/escrows", json=_escrow_payload(user["id"], provider_wallet="bad-wallet"))

    assert response.status_code == 422


def test_cancel_escrow(client):
    escrow = create_escrow(client)

    response = client.post(f"/escrows/{escrow['id']}/cancel")

    assert response.status_code == 200
    assert response.json()["status"] == "CANCELLED"


def test_open_dispute(client):
    escrow = create_escrow(client)

    response = client.post(
        f"/escrows/{escrow['id']}/open-dispute",
        json={"opened_by_wallet": CLIENT_WALLET, "reason": "Scope disagreement"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "DISPUTED"


def test_resolve_dispute_requires_admin_and_updates_status(client):
    escrow = create_escrow(client)
    client.post(f"/escrows/{escrow['id']}/open-dispute", json={"reason": "Needs review"})

    forbidden = client.post(
        f"/escrows/{escrow['id']}/resolve-dispute",
        json={"target_status": "IN_PROGRESS"},
    )
    assert forbidden.status_code == 403

    response = client.post(
        f"/escrows/{escrow['id']}/resolve-dispute",
        json={"target_status": "IN_PROGRESS", "resolution_note": "Admin approved continuation"},
        headers={"X-Admin-API-Key": "change-me-local-admin-key"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "IN_PROGRESS"

