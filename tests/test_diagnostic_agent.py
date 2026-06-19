"""Tests for the Diagnostic Agent — runs without Firebase by mocking firebase_service."""
from unittest.mock import patch, MagicMock


def test_diagnostic_low_risk():
    with patch("agents.diagnostic_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = [{"id": "c1"}]
        mock_fb.get_modules.return_value = [
            {"id": "m1", "title": "Module 1"},
            {"id": "m2", "title": "Module 2"},
        ]
        mock_fb.get_progress.return_value = {"completed_modules": ["m1", "m2"]}
        mock_fb.get_quiz_result_for_module.return_value = {"score": 85}
        mock_fb.get_session_logs.return_value = {"log1": {}, "log2": {}}

        from agents.diagnostic_agent import DiagnosticAgent
        report = DiagnosticAgent().analyze("user_test")

        assert report["user_id"] == "user_test"
        assert report["risk_level"] == "low"
        assert report["completed_modules"] == 2
        assert report["avg_score"] == 85.0


def test_diagnostic_high_risk_lacunes():
    with patch("agents.diagnostic_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = [{"id": "c1"}]
        mock_fb.get_modules.return_value = [
            {"id": "m1", "title": "M1"},
            {"id": "m2", "title": "M2"},
            {"id": "m3", "title": "M3"},
            {"id": "m4", "title": "M4"},
        ]
        mock_fb.get_progress.return_value = {"completed_modules": ["m1", "m2", "m3", "m4"]}
        mock_fb.get_quiz_result_for_module.return_value = {"score": 20}
        mock_fb.get_session_logs.return_value = {}

        from agents.diagnostic_agent import DiagnosticAgent
        report = DiagnosticAgent().analyze("user_struggle")

        assert report["risk_level"] == "high"
        assert len(report["lacunes"]) >= 3
        assert all(l["gravity"] == "high" for l in report["lacunes"])


def test_diagnostic_medium_risk_partial():
    with patch("agents.diagnostic_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = [{"id": "c1"}]
        mock_fb.get_modules.return_value = [
            {"id": "m1", "title": "M1"},
            {"id": "m2", "title": "M2"},
        ]
        mock_fb.get_progress.return_value = {"completed_modules": ["m1", "m2"]}
        scores = iter([{"score": 85}, {"score": 45}])
        mock_fb.get_quiz_result_for_module.side_effect = lambda u, m: next(scores)
        mock_fb.get_session_logs.return_value = {"log1": {}}

        from agents.diagnostic_agent import DiagnosticAgent
        report = DiagnosticAgent().analyze("user_mid")

        assert report["risk_level"] == "medium"
        assert any(l["gravity"] == "medium" for l in report["lacunes"])


def test_diagnostic_no_data():
    with patch("agents.diagnostic_agent.firebase_service") as mock_fb:
        mock_fb.get_all_courses.return_value = []
        mock_fb.get_session_logs.return_value = {}

        from agents.diagnostic_agent import DiagnosticAgent
        report = DiagnosticAgent().analyze("user_new")

        assert report["total_modules"] == 0
        assert report["completed_modules"] == 0
