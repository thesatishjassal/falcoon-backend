from fastapi.testclient import TestClient

from app.core.paging import decode_cursor, encode_cursor
from app.core.security import hash_password, verify_password
from app.main import app


def test_request_id_is_returned_and_validated() -> None:
    with TestClient(app) as client:
        response = client.get("/health", headers={"X-Request-ID": "req_test-1"})

    assert response.status_code == 200
    assert response.headers["x-request-id"] == "req_test-1"


def test_invalid_request_id_is_replaced() -> None:
    with TestClient(app) as client:
        response = client.get("/health", headers={"X-Request-ID": "bad id"})

    assert response.status_code == 200
    assert response.headers["x-request-id"].startswith("req_")


def test_password_hash_verification() -> None:
    encoded = hash_password("example password")

    assert verify_password("example password", encoded)
    assert not verify_password("wrong password", encoded)


def test_page_cursor_round_trip() -> None:
    cursor = encode_cursor(("2026-12-26T00:00:00Z", "id_123"))

    assert decode_cursor(cursor) == ("2026-12-26T00:00:00Z", "id_123")
