"""Tests for the Recommendation Agent — uses real sentence-transformers but mocks Firebase."""
from unittest.mock import patch


def test_recommend_returns_top_k():
    with patch("agents.recommendation_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = [{"id": "c1", "title": "Python"}]
        mock_fb.get_modules.return_value = [
            {"id": "m1", "title": "Python loops", "content": "for and while loops in Python"},
            {"id": "m2", "title": "Cooking recipes", "content": "How to bake a cake"},
            {"id": "m3", "title": "Python functions", "content": "def keyword and lambda"},
            {"id": "m4", "title": "Geography", "content": "Continents and oceans"},
        ]

        from agents.recommendation_agent import RecommendationAgent
        agent = RecommendationAgent()
        lacunes = [{"module_id": "x", "concept": "Python programming", "gravity": "high"}]
        result = agent.recommend("user_test", lacunes, top_k=2)

        assert result["user_id"] == "user_test"
        assert len(result["recommendations"]) == 2
        # Python-related modules should rank above unrelated ones
        top_ids = [r["module_id"] for r in result["recommendations"]]
        assert "m1" in top_ids or "m3" in top_ids


def test_recommend_no_lacunes():
    with patch("agents.recommendation_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = [{"id": "c1"}]
        mock_fb.get_modules.return_value = [{"id": "m1", "title": "test"}]

        from agents.recommendation_agent import RecommendationAgent
        result = RecommendationAgent().recommend("user_test", [])

        assert result["recommendations"] == []


def test_recommend_no_modules():
    with patch("agents.recommendation_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = []

        from agents.recommendation_agent import RecommendationAgent
        result = RecommendationAgent().recommend("user_test", [{"module_id": "x", "concept": "z", "gravity": "high"}])

        assert result["recommendations"] == []


def test_recommend_excludes_lacune_modules():
    with patch("agents.recommendation_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = [{"id": "c1"}]
        mock_fb.get_modules.return_value = [
            {"id": "m1", "title": "Python"},
            {"id": "m2", "title": "Python advanced"},
        ]

        from agents.recommendation_agent import RecommendationAgent
        lacunes = [{"module_id": "m1", "concept": "Python", "gravity": "high"}]
        result = RecommendationAgent().recommend("user_test", lacunes, top_k=5)

        rec_ids = [r["module_id"] for r in result["recommendations"]]
        assert "m1" not in rec_ids
