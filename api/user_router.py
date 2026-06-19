from fastapi import APIRouter, Depends, HTTPException
from typing import List
from schemas.user_schema import UserResponse, UserUpdate
from services.firebase_service import firebase_service
from core.dependencies import get_current_user, require_role

router = APIRouter()


def _to_response(u: dict) -> UserResponse:
    return UserResponse(
        uid=u["uid"],
        email=u["email"],
        full_name=u["full_name"],
        role=u["role"],
        learning_style=u.get("learning_style"),
        initial_level=u.get("initial_level"),
        objectives=u.get("objectives", []),
    )


@router.get("/me", response_model=UserResponse)
def get_profile(current_user: dict = Depends(get_current_user)):
    return _to_response(current_user)


@router.put("/me", response_model=UserResponse)
def update_profile(data: UserUpdate, current_user: dict = Depends(get_current_user)):
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if update_data:
        firebase_service.update_user(current_user["uid"], update_data)
        current_user.update(update_data)
    return _to_response(current_user)


@router.get("/", response_model=List[UserResponse])
def list_users(current_user: dict = Depends(require_role("admin"))):
    return [_to_response(u) for u in firebase_service.get_all_users()]


@router.get("/apprenants", response_model=List[UserResponse])
def list_apprenants(current_user: dict = Depends(require_role("formateur", "admin"))):
    """List only apprenants — accessible to formateurs and admins."""
    return [_to_response(u) for u in firebase_service.get_all_users() if u.get("role") == "apprenant"]


@router.delete("/{user_id}")
def delete_user(user_id: str, current_user: dict = Depends(require_role("admin"))):
    firebase_service.delete_user(user_id)
    return {"message": "User deleted"}
