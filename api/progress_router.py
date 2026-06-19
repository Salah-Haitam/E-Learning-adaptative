from datetime import datetime
from fastapi import APIRouter, Depends
from typing import Optional
from pydantic import BaseModel
from services.firebase_service import firebase_service
from core.dependencies import get_current_user

router = APIRouter()


class ProgressUpdate(BaseModel):
    course_id: str
    module_id: str
    completed: bool = False
    time_spent_seconds: int = 0
    score: Optional[float] = None


@router.get("/")
def get_all_progress(current_user: dict = Depends(get_current_user)):
    return firebase_service.get_all_progress(current_user["uid"])


@router.get("/{course_id}")
def get_course_progress(course_id: str, current_user: dict = Depends(get_current_user)):
    return firebase_service.get_progress(current_user["uid"], course_id) or {}


@router.get("/{course_id}/quiz-scores")
def get_course_quiz_scores(course_id: str, current_user: dict = Depends(get_current_user)):
    """Return { module_id: latest_score } for every module in the course where the user has a quiz result."""
    user_id = current_user["uid"]
    modules = firebase_service.get_modules(course_id)
    scores: dict = {}
    for m in modules:
        result = firebase_service.get_quiz_result_for_module(user_id, m["id"])
        if result is not None:
            scores[m["id"]] = result.get("score", 0)
    return scores


@router.post("/")
def update_progress(data: ProgressUpdate, current_user: dict = Depends(get_current_user)):
    user_id = current_user["uid"]

    firebase_service.log_event(user_id, {
        "type": "module_progress",
        "course_id": data.course_id,
        "module_id": data.module_id,
        "completed": data.completed,
        "time_spent_seconds": data.time_spent_seconds,
        "score": data.score,
        "timestamp": datetime.utcnow().isoformat(),
    })

    existing = firebase_service.get_progress(user_id, data.course_id) or {
        "user_id": user_id,
        "course_id": data.course_id,
        "completed_modules": [],
        "total_time_seconds": 0,
        "last_accessed": None,
    }

    if data.completed and data.module_id not in existing.get("completed_modules", []):
        existing.setdefault("completed_modules", []).append(data.module_id)

    existing["total_time_seconds"] = existing.get("total_time_seconds", 0) + data.time_spent_seconds
    existing["last_accessed"] = datetime.utcnow().isoformat()

    firebase_service.upsert_progress(user_id, data.course_id, existing)
    return {"message": "Progress updated", "progress": existing}
