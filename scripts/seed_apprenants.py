"""Seed two apprenants with quiz history that puts them at intermediate + advanced mastery levels.

Usage:
    python scripts/seed_apprenants.py

Creates:
    - alice@demo.com / Alice@2026 → INTERMEDIATE level
    - bob@demo.com / Bob@2026 → ADVANCED level
"""
import sys
import uuid
from pathlib import Path
from datetime import datetime, timedelta

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from services.firebase_service import firebase_service
from core.security import hash_password


def ensure_user(email: str, password: str, full_name: str) -> str:
    """Return the uid of a user, creating it if missing."""
    existing = firebase_service.get_user_by_email(email)
    if existing:
        return existing["uid"]
    uid = str(uuid.uuid4())
    firebase_service.create_user(uid, {
        "email": email,
        "password_hash": hash_password(password),
        "full_name": full_name,
        "role": "apprenant",
        "learning_style": None,
        "initial_level": "debutant",
        "objectives": [],
        "created_at": datetime.utcnow().isoformat(),
    })
    print(f"  Created user: {email} (uid={uid})")
    return uid


def seed_quiz_results(user_id: str, modules: list, scores: list[float]):
    """Save one quiz_result per (user, module) and mark progress."""
    by_course: dict[str, list[str]] = {}
    base_time = datetime.utcnow() - timedelta(days=7)

    for i, (module, score) in enumerate(zip(modules, scores)):
        ts = (base_time + timedelta(hours=i)).isoformat()
        firebase_service.save_quiz_result({
            "user_id": user_id,
            "module_id": module["id"],
            "score": score,
            "total_questions": 5,
            "correct_answers": int(round(score / 20)),
            "details": [],
            "generated_at": ts,
        })
        by_course.setdefault(module["course_id"], []).append(module["id"])

    # Mark progress: completed modules + total time
    for course_id, module_ids in by_course.items():
        firebase_service.upsert_progress(user_id, course_id, {
            "user_id": user_id,
            "course_id": course_id,
            "completed_modules": module_ids,
            "total_time_seconds": 60 * 15 * len(module_ids),  # 15 min per module
            "last_activity": datetime.utcnow().isoformat(),
        })
    print(f"  Seeded {len(modules)} quiz results across {len(by_course)} courses")


def main():
    # Pull all available modules with their course
    courses = firebase_service.get_all_courses()
    if not courses:
        print("ERROR: No courses exist. Create at least 1 course with modules first (login as formateur).")
        return

    all_modules = []
    for c in courses:
        for m in firebase_service.get_modules(c["id"]):
            m["course_id"] = c["id"]
            m["course_domain"] = c.get("domain", "general")
            all_modules.append(m)

    if len(all_modules) < 3:
        print(f"WARNING: Only {len(all_modules)} module(s) found. Mastery levels will be limited.")
        if not all_modules:
            return

    print(f"Found {len(all_modules)} module(s) across {len(courses)} course(s).")
    print()

    # ── Alice : INTERMEDIATE (3 quizzes, 65-75%) ──
    print("=== ALICE (INTERMEDIATE) ===")
    alice_id = ensure_user("alice@demo.com", "Alice@2026", "Alice Apprenant")
    alice_modules = all_modules[:3]
    alice_scores = [70.0, 65.0, 72.0]
    seed_quiz_results(alice_id, alice_modules, alice_scores)
    print()

    # ── Bob : ADVANCED (5 quizzes, 85-95%) ──
    print("=== BOB (ADVANCED) ===")
    bob_id = ensure_user("bob@demo.com", "Bob@2026", "Bob Apprenant")
    # Use up to 5 modules; if fewer exist, repeat the available ones
    bob_modules = (all_modules * 2)[:5]
    bob_scores = [90.0, 85.0, 95.0, 88.0, 92.0]
    seed_quiz_results(bob_id, bob_modules, bob_scores)
    print()

    print("=" * 60)
    print("SEED COMPLETE — Login credentials:")
    print("=" * 60)
    print(f"  INTERMEDIATE : alice@demo.com / Alice@2026")
    print(f"  ADVANCED     : bob@demo.com / Bob@2026")
    print("=" * 60)
    print()
    print("Login as each user, click 'Analyser mon profil' to trigger the agents,")
    print("then open a module Quiz to see how the difficulty adapts.")


if __name__ == "__main__":
    main()
