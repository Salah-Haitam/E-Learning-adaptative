"""Show what is stored in DB vs what is computed dynamically."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from services.firebase_service import firebase_service
from agents.diagnostic_agent import diagnostic_agent

for email in ("alice@demo.com", "bob@demo.com"):
    user = firebase_service.get_user_by_email(email)
    print("=" * 60)
    print(f"  EN BASE (users/{email})")
    print("=" * 60)
    print(f"  email         : {user['email']}")
    print(f"  full_name     : {user['full_name']}")
    print(f"  role          : {user['role']}")
    print(f"  initial_level : {user['initial_level']}   <-- STATIQUE en base")
    print()

    report = diagnostic_agent.analyze(user["uid"])
    print(f"  CALCULE PAR L'AGENT DIAGNOSTIC (a la volee)")
    print(f"  ----------------------------------------")
    print(f"  avg_score     : {report['avg_score']}%")
    print(f"  overall level : {report['overall_mastery']['level']}   <-- DYNAMIQUE, derive des scores")
    print(f"  per-domain    : {report['mastery_per_domain']}")
    print()
    print()
