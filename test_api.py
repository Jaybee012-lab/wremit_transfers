import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
VALID = {"customerId": 1, "recipientId": 1, "amount": 100}


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_create_then_cancel_once():
    created = client.post("/transfers", json=VALID)
    assert created.status_code == 201
    body = created.json()
    assert (body["fee"], body["total"], body["status"]) == ("3.00", "103.00", "PENDING")

    url = f"/transfers/{body['id']}/cancel"
    assert client.patch(url).json()["status"] == "CANCELLED"
    assert client.patch(url).status_code == 409


@pytest.mark.parametrize("change", [
    {"amount": 9.99}, {"amount": 1000.01}, {"amount": 10.001}, {"amount": "abc"},
    {"customerId": 9999}, {"recipientId": 3},  # recipient 3 belongs to customer 2
])
def test_invalid_input(change):
    response = client.post("/transfers", json={**VALID, **change})
    assert response.status_code == 400
    assert response.json()["detail"]


def test_missing_transfer():
    assert client.get("/transfers/999999").status_code == 404


def test_status_filter():
    rows = client.get("/customers/1/transfers?status=PAID").json()
    assert rows and all(r["status"] == "PAID" for r in rows)
