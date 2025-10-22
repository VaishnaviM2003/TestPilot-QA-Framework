# tests/api/test_auth_api.py
"""
Covers:
- API integration tests (TestClient)
- 401 error path (Invalid credentials)
- Using Test Doubles (monkeypatch to simulate expired token)
- Markers & Reports
"""
import pytest
from jose import jwt
from app.security import JWT_SECRET, JWT_ALG

@pytest.mark.smoke
def test_login_success(client):
    resp = client.post("/auth/login", json={"username_or_email":"admin", "password":"admin123"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data and data["token_type"] == "bearer"

def test_login_invalid_credentials(client):
    resp = client.post("/auth/login", json={"username_or_email":"admin", "password":"wrong"})
    assert resp.status_code == 401

def test_me_with_expired_token_using_double(client, monkeypatch):
    """
    Using Test Doubles: force decode to return None like an expired token
    """
    from app.security import decode_token as real_decode

    def fake_decode_token(_token: str):
        return None

    # Arrange: patch decode_token only for this test
    monkeypatch.setattr("app.routers.auth.decode_token", fake_decode_token)

    # Act
    headers = {"Authorization": "Bearer fake.token.value"}
    resp = client.get("/auth/me", headers=headers)

    # Assert: 401 due to invalid/expired token
    assert resp.status_code == 401

    # Clean-up is automatic; monkeypatch only applies to this test
