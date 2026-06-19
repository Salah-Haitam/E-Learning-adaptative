from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from schemas.quiz_schema import QuizSubmit
from agents.quiz_agent import quiz_agent
from agents.diagnostic_agent import compute_mastery
from services.firebase_service import firebase_service
from core.dependencies import get_current_user

router = APIRouter()


def _find_module(module_id: str) -> tuple[dict | None, dict | None]:
    for course in firebase_service.get_all_courses():
        m = firebase_service.get_module(course["id"], module_id)
        if m:
            return m, course
    return None, None


def _user_mastery_for_course(user_id: str, course: dict) -> str:
    """Compute the user's current mastery level for a course's domain."""
    domain = course.get("domain", "general")
    domain_scores = []
    domain_completed_count = 0
    domain_total = 0
    for c in firebase_service.get_all_courses():
        if c.get("domain") != domain:
            continue
        modules = firebase_service.get_modules(c["id"])
        progress = firebase_service.get_progress(user_id, c["id"]) or {}
        completed = progress.get("completed_modules", [])
        domain_total += len(modules)
        for m in modules:
            if m["id"] in completed:
                domain_completed_count += 1
            qr = firebase_service.get_quiz_result_for_module(user_id, m["id"])
            if qr:
                domain_scores.append(qr.get("score", 0))
    completion_rate = (domain_completed_count / domain_total) if domain_total > 0 else 0
    return compute_mastery(domain_scores, completion_rate)["level"]


@router.get("/summary/{module_id}")
def get_adaptive_summary(module_id: str, current_user: dict = Depends(get_current_user)):
    """Return a Claude-generated summary of the module, adapted to the user's mastery level."""
    module, course = _find_module(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    user_level = _user_mastery_for_course(current_user["uid"], course)
    summary = quiz_agent.generate_adaptive_summary(
        module_title=module.get("title", ""),
        module_content=module.get("content", ""),
        user_level=user_level,
    )
    return {
        "module_id": module_id,
        "module_title": module.get("title", ""),
        "user_level": user_level,
        "summary": summary,
    }


@router.get("/{module_id}")
def get_quiz(module_id: str, current_user: dict = Depends(get_current_user)):
    module, course = _find_module(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")

    user_level = _user_mastery_for_course(current_user["uid"], course)
    questions = quiz_agent.generate_quiz(
        module_title=module.get("title", ""),
        module_content=module.get("content", ""),
        user_level=user_level,
    )

    return {
        "module_id": module_id,
        "module_title": module.get("title", ""),
        "user_level": user_level,
        "questions": questions,
        "generated_at": datetime.utcnow().isoformat(),
    }


PASS_THRESHOLD = 70.0


@router.post("/submit")
def submit_quiz(data: QuizSubmit, current_user: dict = Depends(get_current_user)):
    user_id = current_user["uid"]

    result = quiz_agent.grade_quiz(
        questions=[q.model_dump() for q in data.questions],
        answers=[a.model_dump() for a in data.answers],
    )
    result["user_id"] = user_id
    result["module_id"] = data.module_id

    firebase_service.save_quiz_result(result)

    firebase_service.log_event(user_id, {
        "type": "quiz_completed",
        "module_id": data.module_id,
        "score": result["score"],
        "timestamp": datetime.utcnow().isoformat(),
    })

    # If the student passed, mark the module as completed so the next week unlocks
    if result["score"] >= PASS_THRESHOLD:
        _, course = _find_module(data.module_id)
        if course:
            course_id = course["id"]
            existing = firebase_service.get_progress(user_id, course_id) or {
                "user_id": user_id,
                "course_id": course_id,
                "completed_modules": [],
                "total_time_seconds": 0,
            }
            if data.module_id not in existing.get("completed_modules", []):
                existing.setdefault("completed_modules", []).append(data.module_id)
                existing["last_accessed"] = datetime.utcnow().isoformat()
                firebase_service.upsert_progress(user_id, course_id, existing)
        result["module_passed"] = True
    else:
        result["module_passed"] = False

    result["pass_threshold"] = PASS_THRESHOLD
    return result
