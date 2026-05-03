from tests.helpers import create_escrow


def test_create_milestone(client):
    escrow = create_escrow(client)

    response = client.post(
        f"/escrows/{escrow['id']}/milestones",
        json={"description": "Initial delivery", "amount_eth": "0.4"},
    )

    assert response.status_code == 201
    assert response.json()["status"] == "PENDING"


def test_create_milestone_rejects_total_above_escrow_amount(client):
    escrow = create_escrow(client, amount="1.0")

    response = client.post(
        f"/escrows/{escrow['id']}/milestones",
        json={"description": "Too large", "amount_eth": "1.1"},
    )

    assert response.status_code == 400
    assert "Milestones total" in response.json()["detail"]


def test_approve_milestone(client):
    escrow = create_escrow(client)
    milestone = client.post(
        f"/escrows/{escrow['id']}/milestones",
        json={"description": "API implementation", "amount_eth": "0.5"},
    ).json()

    response = client.post(f"/milestones/{milestone['id']}/approve")

    assert response.status_code == 200
    assert response.json()["status"] == "APPROVED"
    assert response.json()["approved_at"] is not None


def test_approve_milestone_rejects_disputed_escrow(client):
    escrow = create_escrow(client)
    milestone = client.post(
        f"/escrows/{escrow['id']}/milestones",
        json={"description": "API implementation", "amount_eth": "0.5"},
    ).json()
    client.post(f"/escrows/{escrow['id']}/open-dispute", json={"reason": "Quality issue"})

    response = client.post(f"/milestones/{milestone['id']}/approve")

    assert response.status_code == 400
    assert "disputed" in response.json()["detail"].lower()

