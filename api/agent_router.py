from fastapi import APIRouter, Depends, HTTPException
from agents.orchestrator import orchestrator
from agents.clustering_agent import clustering_agent
from agents.external_reco_agent import external_reco_agent
from services.firebase_service import firebase_service
from core.dependencies import get_current_user, require_role

router = APIRouter()


@router.post("/run")
def run_pipeline(current_user: dict = Depends(get_current_user)):
    return orchestrator.run_pipeline(current_user["uid"])


@router.get("/diagnostic")
def get_diagnostic(current_user: dict = Depends(get_current_user)):
    data = firebase_service.get_diagnostic(current_user["uid"])
    if not data:
        raise HTTPException(status_code=404, detail="No diagnostic found. Run /agent/run first.")
    return data


@router.get("/recommendations")
def get_recommendations(current_user: dict = Depends(get_current_user)):
    data = firebase_service.get_recommendations(current_user["uid"])
    if not data:
        raise HTTPException(status_code=404, detail="No recommendations found. Run /agent/run first.")
    return data


@router.get("/diagnostic/{user_id}")
def get_diagnostic_for_user(user_id: str, current_user: dict = Depends(require_role("formateur", "admin"))):
    """Return the user's diagnostic, or null if they haven't run it yet (not an error)."""
    return firebase_service.get_diagnostic(user_id)


@router.post("/clusters")
def run_clustering(current_user: dict = Depends(require_role("formateur", "admin"))):
    """Train K-Means on the live learner population and return the clusters."""
    return clustering_agent.cluster()


@router.get("/clusters")
def get_clusters(current_user: dict = Depends(require_role("formateur", "admin"))):
    """Return the latest saved clustering snapshot, if any."""
    data = firebase_service.get_clustering()
    if not data:
        raise HTTPException(status_code=404, detail="No clustering yet. POST /agent/clusters to train.")
    return data


@router.get("/external-recommendations")
def get_external_recommendations(top_k: int = 6, current_user: dict = Depends(get_current_user)):
    """Recommande des cours externes (Coursera, edX, MIT...) basés sur les lacunes de l'apprenant."""
    diagnostic = firebase_service.get_diagnostic(current_user["uid"])
    if not diagnostic:
        raise HTTPException(
            status_code=404,
            detail="Aucun diagnostic trouvé. Lance d'abord /agent/run pour identifier tes lacunes.",
        )
    lacunes = diagnostic.get("lacunes", [])
    user_level = diagnostic.get("overall_mastery", {}).get("level", "intermediaire")
    return external_reco_agent.recommend(
        user_id=current_user["uid"],
        lacunes=lacunes,
        top_k=top_k,
        user_level=user_level,
    )


@router.get("/external-recommendations/{course_id}/content")
def get_external_course_content(course_id: str, current_user: dict = Depends(get_current_user)):
    """Génère un aperçu pédagogique INTERNE du cours externe, adapté au niveau de l'apprenant."""
    course = external_reco_agent.get_course(course_id)
    if not course:
        raise HTTPException(status_code=404, detail=f"Cours externe introuvable: {course_id}")

    diagnostic = firebase_service.get_diagnostic(current_user["uid"]) or {}
    user_level = diagnostic.get("overall_mastery", {}).get("level", "intermediaire")
    lacunes = diagnostic.get("lacunes", [])

    return external_reco_agent.generate_overview(
        course_id=course_id,
        user_level=user_level,
        lacunes=lacunes,
    )
