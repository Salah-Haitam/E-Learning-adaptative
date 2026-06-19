from pydantic import BaseModel, EmailStr
from typing import Optional, List
from enum import Enum


class Role(str, Enum):
    apprenant = "apprenant"
    formateur = "formateur"
    admin = "admin"


class LearningStyle(str, Enum):
    visual = "visual"
    auditory = "auditory"
    reading = "reading"
    kinesthetic = "kinesthetic"


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: Role = Role.apprenant
    learning_style: Optional[LearningStyle] = None
    initial_level: Optional[str] = "debutant"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    learning_style: Optional[str] = None
    initial_level: Optional[str] = None
    objectives: Optional[List[str]] = None


class UserResponse(BaseModel):
    uid: str
    email: str
    full_name: str
    role: str
    learning_style: Optional[str] = None
    initial_level: Optional[str] = None
    objectives: Optional[List[str]] = []


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class RefreshRequest(BaseModel):
    refresh_token: str
