"""Tests for security helpers (hashing + JWT). No Firebase needed."""
import os

# Set required env vars before importing modules that need them
os.environ.setdefault("FIREBASE_PROJECT_ID", "test")
os.environ.setdefault("FIREBASE_PRIVATE_KEY_ID", "test")
os.environ.setdefault("FIREBASE_PRIVATE_KEY", "test")
os.environ.setdefault("FIREBASE_CLIENT_EMAIL", "test@test.com")
os.environ.setdefault("FIREBASE_CLIENT_ID", "test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-tests-only")
os.environ.setdefault("ANTHROPIC_API_KEY", "test")

from core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token


def test_hash_and_verify_password():
    password = "MySecretP@ss123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_create_and_decode_access_token():
    data = {"sub": "user123", "email": "test@test.com", "role": "apprenant"}
    token = create_access_token(data)
    decoded = decode_token(token)

    assert decoded is not None
    assert decoded["sub"] == "user123"
    assert decoded["email"] == "test@test.com"
    assert decoded["role"] == "apprenant"
    assert decoded["type"] == "access"
    assert "exp" in decoded


def test_create_and_decode_refresh_token():
    data = {"sub": "user123", "email": "x@y.com", "role": "formateur"}
    token = create_refresh_token(data)
    decoded = decode_token(token)

    assert decoded["type"] == "refresh"


def test_decode_invalid_token():
    assert decode_token("not.a.valid.token") is None
    assert decode_token("") is None


def test_password_hashes_are_different():
    p = "samepass"
    h1 = hash_password(p)
    h2 = hash_password(p)
    assert h1 != h2  # bcrypt salt makes each hash unique
    assert verify_password(p, h1)
    assert verify_password(p, h2)
