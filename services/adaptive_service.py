"""
Adaptive course service: computes the learner's level for a given course
and the list of weeks to display based on that level.

Logic:
  - Débutant      → all weeks (no reduction)
  - Intermédiaire → skip the first week (foundation/intro already known)
  - Avancé        → skip the first half of weeks (foundations + intermediate)

Level determination per course:
  1. If the learner has already taken quizzes in this course:
        avg_score >= 80  → avance
        60 <= avg < 80   → intermediaire
        avg < 60         → debutant
  2. Otherwise, fall back to the global diagnostic risk_level:
        low    → avance
        medium → intermediaire
        high   → debutant
  3. Otherwise (no quiz + no diagnostic) → debutant (full content).

The learner's role matters too: formateurs and admins always see all weeks
(they need full visibility to manage content).
"""
from typing import Literal
from services.firebase_service import firebase_service


Level = Literal["debutant", "intermediaire", "avance"]


_RISK_TO_LEVEL: dict[str, Level] = {
    "low": "avance",
    "medium": "intermediaire",
    "high": "debutant",
}


def compute_learner_level(user_id: str, course_id: str) -> Level:
    """Return the learner's adaptive level for this course."""
    modules = firebase_service.get_modules(course_id)
    scores: list[float] = []
    for m in modules:
        result = firebase_service.get_quiz_result_for_module(user_id, m["id"])
        if result is not None and result.get("score") is not None:
            scores.append(float(result["score"]))

    if scores:
        avg = sum(scores) / len(scores)
        if avg >= 80:
            return "avance"
        if avg >= 60:
            return "intermediaire"
        return "debutant"

    diag = firebase_service.get_diagnostic(user_id)
    if diag and diag.get("risk_level") in _RISK_TO_LEVEL:
        return _RISK_TO_LEVEL[diag["risk_level"]]

    return "debutant"


def compute_effective_weeks(all_weeks: list[int], level: Level) -> list[int]:
    """
    Filter weeks based on level. Skips the FIRST weeks (foundations) for
    higher levels, keeping the more advanced content at the end.
    """
    weeks = sorted(set(all_weeks))
    if not weeks:
        return []

    if level == "debutant":
        return weeks
    if level == "intermediaire":
        return weeks[1:] if len(weeks) > 1 else weeks
    # avance: skip first half (rounded down). For 4 weeks → keep last 2.
    skip = len(weeks) // 2
    return weeks[skip:] if skip < len(weeks) else weeks[-1:]


def get_adaptive_plan(user_id: str, course_id: str, user_role: str) -> dict:
    """
    Returns:
      {
        "learner_level": "debutant" | "intermediaire" | "avance",
        "all_weeks":      [1, 2, 3, 4],
        "effective_weeks":[3, 4],
        "skipped_weeks":  [1, 2],
      }
    Formateurs and admins always see every week (no adaptation).
    """
    modules = firebase_service.get_modules(course_id)
    all_weeks = sorted({m.get("week", 1) for m in modules})

    if user_role in ("formateur", "admin"):
        return {
            "learner_level": "avance",
            "all_weeks": all_weeks,
            "effective_weeks": all_weeks,
            "skipped_weeks": [],
        }

    level = compute_learner_level(user_id, course_id)
    effective = compute_effective_weeks(all_weeks, level)
    skipped = [w for w in all_weeks if w not in effective]

    return {
        "learner_level": level,
        "all_weeks": all_weeks,
        "effective_weeks": effective,
        "skipped_weeks": skipped,
    }
