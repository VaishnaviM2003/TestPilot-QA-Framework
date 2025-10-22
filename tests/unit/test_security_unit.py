# tests/unit/test_security_unit.py
"""
Covers:
- Unit Testing Fundamentals (test case, runner, suite via pytest discovery)
- Arrange-Act-Assert pattern
- Parametrization with PyTest
- Exception checking
"""
import pytest
from app.security import hash_password, verify_password

@pytest.mark.parametrize("plain", ["admin123", "P@ssw0rd!", "短密码"])
def test_hash_and_verify_roundtrip(plain):
    # Arrange
    # Act
    hashed = hash_password(plain)
    # Assert
    assert hashed != plain
    assert verify_password(plain, hashed) is True
    assert verify_password(plain + "x", hashed) is False

def test_verify_password_wrong_type_raises():
    with pytest.raises(Exception):
        # Deliberately wrong types to illustrate exception checking
        verify_password(None, 123)  # type: ignore[arg-type]
