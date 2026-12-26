from fastapi.testclient import TestClient

from app.core.auth import AuthenticatedUser, get_current_coach
from app.main import app


def test_private_routes_reject_missing_authentication() -> None:
    paths = (
        "/v1/auth/me",
        "/v1/coach/today",
        "/v1/coach/sessions",
        "/v1/coach/website-keys",
        "/v1/coach/availability",
        "/v1/coach/bookings",
        "/v1/coach/clients",
        "/v1/coach/notifications",
        "/v1/coach/events",
        "/v1/client/bookings",
        "/v1/admin/coaches",
    )
    with TestClient(app) as client:
        responses = [client.get(path) for path in paths]

    assert [response.status_code for response in responses] == [401] * len(paths)
    assert all(response.json()["error"]["code"] == "not_logged_in" for response in responses)


def test_unimplemented_private_route_returns_contract_error() -> None:
    app.dependency_overrides[get_current_coach] = lambda: AuthenticatedUser(
        user_id="usr_test",
        role="coach",
        coach_id="co_test",
    )
    try:
        with TestClient(app) as client:
            response = client.get("/v1/coach/sessions")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 501
    assert response.json()["error"]["code"] == "not_implemented"


def test_refresh_token_is_documented_as_cookie() -> None:
    operation = app.openapi()["paths"]["/v1/auth/refresh"]["post"]

    assert any(
        parameter["name"] == "refresh_token" and parameter["in"] == "cookie"
        for parameter in operation["parameters"]
    )
