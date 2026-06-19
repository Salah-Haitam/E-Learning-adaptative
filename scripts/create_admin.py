"""Create an admin user directly in Firestore (bypasses public registration block)."""
import sys
import uuid
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.firebase_service import firebase_service
from core.security import hash_password

ADMIN_EMAIL = "admin@eduai.com"
ADMIN_PASSWORD = "Admin@2026"
ADMIN_NAME = "Administrateur"


def main():
    existing = firebase_service.get_user_by_email(ADMIN_EMAIL)
    if existing:
        print(f"Admin already exists: {ADMIN_EMAIL} (uid={existing['uid']})")
        return

    user_id = str(uuid.uuid4())
    user_doc = {
        "email": ADMIN_EMAIL,
        "password_hash": hash_password(ADMIN_PASSWORD),
        "full_name": ADMIN_NAME,
        "role": "admin",
        "learning_style": None,
        "initial_level": None,
        "objectives": [],
        "created_at": datetime.utcnow().isoformat(),
    }
    firebase_service.create_user(user_id, user_doc)
    print("=" * 60)
    print("ADMIN ACCOUNT CREATED")
    print("=" * 60)
    print(f"  Email    : {ADMIN_EMAIL}")
    print(f"  Password : {ADMIN_PASSWORD}")
    print(f"  UID      : {user_id}")
    print("=" * 60)


if __name__ == "__main__":
    main()
