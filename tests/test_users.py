from tests.helpers import CLIENT_WALLET, create_user


def test_create_user(client):
    user = create_user(client)

    assert user["id"] > 0
    assert user["name"] == "Alice"
    assert user["wallet_address"].lower() == CLIENT_WALLET.lower()


def test_create_user_rejects_invalid_wallet(client):
    response = client.post(
        "/users",
        json={"name": "Alice", "email": "alice@example.com", "wallet_address": "not-a-wallet"},
    )

    assert response.status_code == 422


def test_get_user_by_wallet(client):
    created = create_user(client)

    response = client.get(f"/users/by-wallet/{CLIENT_WALLET}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]

