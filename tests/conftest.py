"""Pytest configuration — sets dummy env vars for tests so imports don't fail."""
import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Set dummy env vars so config.py imports work even without a real .env
os.environ.setdefault("FIREBASE_PROJECT_ID", "test-project")
os.environ.setdefault("FIREBASE_PRIVATE_KEY_ID", "test")
os.environ.setdefault("FIREBASE_PRIVATE_KEY", "-----BEGIN PRIVATE KEY-----\\nTEST\\n-----END PRIVATE KEY-----\\n")
os.environ.setdefault("FIREBASE_CLIENT_EMAIL", "test@test.com")
os.environ.setdefault("FIREBASE_CLIENT_ID", "123")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-for-tests-only-not-for-production")
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test")
