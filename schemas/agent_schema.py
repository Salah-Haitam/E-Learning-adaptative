from pydantic import BaseModel
from typing import List, Optional


class Lacune(BaseModel):
    module_id: str
    module_title: str
    concept: str
    gravity: str
    score: Optional[float] = None


class DiagnosticReport(BaseModel):
    user_id: str
    lacunes: List[Lacune]
    risk_level: str
    total_modules: int
    completed_modules: int
    avg_score: float
    message: str
    generated_at: Optional[str] = None


class RecommendedModule(BaseModel):
    module_id: str
    course_id: str
    title: str
    similarity_score: float
    reason: str


class RecommendationResult(BaseModel):
    user_id: str
    recommendations: List[RecommendedModule]
    generated_at: str


class AgentPipelineResult(BaseModel):
    user_id: str
    diagnostic: DiagnosticReport
    recommendations: RecommendationResult
    message: str
    generated_at: Optional[str] = None


class ChatMessageRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
