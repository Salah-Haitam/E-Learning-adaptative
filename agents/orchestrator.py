from datetime import datetime
from agents.diagnostic_agent import diagnostic_agent
from agents.recommendation_agent import recommendation_agent


class AgentOrchestrator:
    def run_pipeline(self, user_id: str) -> dict:
        # Step 1 — Diagnostic Agent
        diagnostic_report = diagnostic_agent.analyze(user_id)
        lacunes = diagnostic_report.get("lacunes", [])
        overall = diagnostic_report.get("overall_mastery", {}).get("level", "intermediaire")
        per_domain = diagnostic_report.get("mastery_per_domain", {})

        # Step 2 — Recommendation Agent (uses lacunes + mastery from diagnostic)
        recommendations = recommendation_agent.recommend(
            user_id, lacunes, user_level=overall, mastery_per_domain=per_domain,
        )

        return {
            "user_id": user_id,
            "diagnostic": diagnostic_report,
            "recommendations": recommendations,
            "message": diagnostic_report.get("message", ""),
            "generated_at": datetime.utcnow().isoformat(),
        }


orchestrator = AgentOrchestrator()
