from pydantic import BaseModel
from typing import Optional, List


class ModuleCreate(BaseModel):
    title: str
    content: str
    order: int
    week: int = 1
    estimated_minutes: int = 30
    difficulty: str = "intermediaire"
    prerequisites: Optional[List[str]] = []
    tags: Optional[List[str]] = []
    video_url: Optional[str] = None
    pdf_url: Optional[str] = None


class ModuleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    order: Optional[int] = None
    week: Optional[int] = None
    estimated_minutes: Optional[int] = None
    difficulty: Optional[str] = None
    prerequisites: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    video_url: Optional[str] = None
    pdf_url: Optional[str] = None


class ModuleResponse(BaseModel):
    id: str
    title: str
    content: str
    order: int
    week: int = 1
    estimated_minutes: int = 30
    difficulty: str = "intermediaire"
    prerequisites: List[str] = []
    tags: List[str] = []
    video_url: Optional[str] = None
    pdf_url: Optional[str] = None
    pdf_filename: Optional[str] = None
    course_id: Optional[str] = None


class CourseCreate(BaseModel):
    title: str
    description: str
    domain: str
    difficulty: str = "intermediaire"
    tags: Optional[List[str]] = []
    thumbnail_url: Optional[str] = None


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    domain: Optional[str] = None
    difficulty: Optional[str] = None
    tags: Optional[List[str]] = None
    thumbnail_url: Optional[str] = None


class CourseResponse(BaseModel):
    id: str
    title: str
    description: str
    domain: str
    difficulty: str = "intermediaire"
    tags: List[str] = []
    thumbnail_url: Optional[str] = None
    created_by: Optional[str] = None
