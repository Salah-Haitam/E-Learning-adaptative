"""Tests for the Quiz Agent grading logic (no Claude API call required)."""
from agents.quiz_agent import QuizAgent


def test_grade_all_correct():
    qs = [
        {"id": "q1", "correct_answer": "A", "feedback": "Bien!"},
        {"id": "q2", "correct_answer": "B", "feedback": "Bien!"},
    ]
    answers = [
        {"question_id": "q1", "answer": "A"},
        {"question_id": "q2", "answer": "B"},
    ]
    result = QuizAgent().grade_quiz(qs, answers)

    assert result["score"] == 100.0
    assert result["correct_answers"] == 2
    assert result["total_questions"] == 2
    assert all(d["correct"] for d in result["details"])


def test_grade_partial():
    qs = [
        {"id": "q1", "correct_answer": "A", "feedback": "Faux: c'est A"},
        {"id": "q2", "correct_answer": "C", "feedback": "Faux: c'est C"},
    ]
    answers = [
        {"question_id": "q1", "answer": "A"},
        {"question_id": "q2", "answer": "B"},
    ]
    result = QuizAgent().grade_quiz(qs, answers)

    assert result["score"] == 50.0
    assert result["correct_answers"] == 1
    assert result["details"][0]["correct"] is True
    assert result["details"][1]["correct"] is False
    assert "c'est C" in result["details"][1]["feedback"]


def test_grade_all_wrong():
    qs = [{"id": "q1", "correct_answer": "A", "feedback": "Non"}]
    answers = [{"question_id": "q1", "answer": "D"}]
    result = QuizAgent().grade_quiz(qs, answers)

    assert result["score"] == 0.0
    assert result["correct_answers"] == 0


def test_grade_missing_answer():
    qs = [{"id": "q1", "correct_answer": "A", "feedback": "Non"}]
    answers = []
    result = QuizAgent().grade_quiz(qs, answers)

    assert result["score"] == 0.0
    assert result["details"][0]["correct"] is False


def test_grade_empty_quiz():
    result = QuizAgent().grade_quiz([], [])
    assert result["score"] == 0
    assert result["total_questions"] == 0
