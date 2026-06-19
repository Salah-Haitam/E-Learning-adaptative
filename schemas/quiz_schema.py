from pydantic import BaseModel
from typing import List, Optional


class QuizOption(BaseModel):
    label: str
    text: str


class QuizQuestion(BaseModel):
    id: str
    question: str
    options: List[QuizOption]
    correct_answer: str
    feedback: str


class QuizResponse(BaseModel):
    module_id: str
    module_title: str
    questions: List[QuizQuestion]
    generated_at: str


class QuizSubmitAnswer(BaseModel):
    question_id: str
    answer: str


class QuizSubmit(BaseModel):
    module_id: str
    questions: List[QuizQuestion]
    answers: List[QuizSubmitAnswer]


class QuizResultDetail(BaseModel):
    question_id: str
    correct: bool
    feedback: str


class QuizResult(BaseModel):
    module_id: str
    user_id: Optional[str] = None
    score: float
    total_questions: int
    correct_answers: int
    details: List[QuizResultDetail]
    generated_at: str
