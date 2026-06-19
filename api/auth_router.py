import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, status
from schemas.user_schema import UserCreate, UserLogin, UserResponse, TokenResponse, RefreshRequest
from services.firebase_service import firebase_service
from core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from core.dependencies import get_current_user

router = APIRouter()


def _build_user_response(uid: str, doc: dict) -> UserResponse:
    return UserResponse(
        uid=uid,
        email=doc["email"],
        full_name=doc["full_name"],
        role=doc["role"],
        learning_style=doc.get("learning_style"),
        initial_level=doc.get("initial_level"),
        objectives=doc.get("objectives", []),
    )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate):
    if data.role.value == "admin":
        raise HTTPException(status_code=403, detail="Admin accounts cannot be created via public registration")
    if firebase_service.get_user_by_email(data.email):
        raise HTTPException(status_code=400, detail="Email already registered")

    user_id = str(uuid.uuid4())
    initial_level = "debutant" if data.role.value == "apprenant" else None
    user_doc = {
        "email": data.email,
        "password_hash": hash_password(data.password),
        "full_name": data.full_name,
        "role": data.role.value,
        "learning_style": data.learning_style.value if data.learning_style else None,
        "initial_level": initial_level,
        "objectives": [],
        "created_at": datetime.utcnow().isoformat(),
    }
    firebase_service.create_user(user_id, user_doc)

    token_data = {"sub": user_id, "email": data.email, "role": data.role.value}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
        user=_build_user_response(user_id, user_doc),
    )


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin):
    user = firebase_service.get_user_by_email(data.email)
    if not user or not verify_password(data.password, user.get("password_hash", "")):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    uid = user["uid"]
    token_data = {"sub": uid, "email": user["email"], "role": user["role"]}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
        user=_build_user_response(uid, user),
    )


@router.post("/refresh")
def refresh_token(data: RefreshRequest):
    payload = decode_token(data.refresh_token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    token_data = {"sub": payload["sub"], "email": payload["email"], "role": payload["role"]}
    return {"access_token": create_access_token(token_data), "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    return _build_user_response(current_user["uid"], current_user)
