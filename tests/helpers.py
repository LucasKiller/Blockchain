from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient


CLIENT_WALLET = "0x1111111111111111111111111111111111111111"
PROVIDER_WALLET = "0x2222222222222222222222222222222222222222"
RECEIVER_WALLET = "0x0000000000000000000000000000000000000000"


def create_user(client: TestClient, wallet: str = CLIENT_WALLET) -> dict:
    response = client.post(
        "/users",
        json={"name": "Alice", "email": "alice@example.com", "wallet_address": wallet},
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_escrow(client: TestClient, amount: str = "1.0") -> dict:
    user = create_user(client)
    response = client.post(
        "/escrows",
        json={
            "client_id": user["id"],
            "provider_wallet_address": PROVIDER_WALLET,
            "description": "Build an API integration",
            "total_amount_eth": amount,
            "deadline_at": (datetime.now(timezone.utc) + timedelta(days=7)).isoformat(),
        },
    )
    assert response.status_code == 201, response.text
    return response.json()

