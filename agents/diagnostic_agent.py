from datetime import datetime
from services.firebase_service import firebase_service


def compute_mastery(scores: list, completion_rate: float) -> dict:
    """Compute mastery level + numeric progress (0-100) from a list of quiz scores.

    Thresholds (avg score is the primary signal):
      - avance       : avg >= 85
      - intermediaire: avg >= 60
      - debutant     : otherwise (or no quiz attempts yet)
    """
    if not scores:
        return {"level": "debutant", "progress": 0, "avg": 0, "n": 0}
    avg = sum(scores) / len(scores)
    n = len(scores)

    if avg >= 85:
        level = "avance"
    elif avg >= 60:
        level = "intermediaire"
    else:
        level = "debutant"

    return {"level": level, "progress": round(avg, 1), "avg": round(avg, 1), "n": n}


class DiagnosticAgent:
    def analyze(self, user_id: str) -> dict:
        courses = firebase_service.get_all_courses()
        session_logs = firebase_service.get_session_logs(user_id)

        lacunes = []
        all_scores = []
        total_modules = 0
        completed_modules_count = 0

        # Track scores + completion per domain (course.domain) for per-domain mastery
        domain_scores: dict = {}
        domain_modules: dict = {}     # domain -> total modules
        domain_completed: dict = {}   # domain -> completed count

        for course in courses:
            course_id = course["id"]
            domain = course.get("domain", "general")
            modules = firebase_service.get_modules(course_id)
            progress = firebase_service.get_progress(user_id, course_id) or {}
            completed = progress.get("completed_modules", [])

            domain_modules.setdefault(domain, 0)
            domain_completed.setdefault(domain, 0)
            domain_scores.setdefault(domain, [])
            domain_modules[domain] += len(modules)

            for module in modules:
                total_modules += 1
                module_id = module["id"]
                quiz_result = firebase_service.get_quiz_result_for_module(user_id, module_id)

                if module_id in completed:
                    completed_modules_count += 1
                    domain_completed[domain] += 1

                if quiz_result:
                    score = quiz_result.get("score", 0)
                    all_scores.append(score)
                    domain_scores[domain].append(score)
                    if score < 60:
                        lacunes.append({
                            "module_id": module_id,
                            "module_title": module.get("title", ""),
                            "concept": module.get("title", ""),
                            "domain": domain,
                            "gravity": "high" if score < 30 else "medium",
                            "score": score,
                        })

        avg_score = sum(all_scores) / len(all_scores) if all_scores else 0
        completion_rate = completed_modules_count / total_modules if total_modules > 0 else 0
        high_lacunes = sum(1 for l in lacunes if l["gravity"] == "high")
        medium_lacunes = sum(1 for l in lacunes if l["gravity"] == "medium")
        logs_list = list(session_logs.values()) if isinstance(session_logs, dict) else []

        if high_lacunes >= 3 or (not logs_list and completion_rate < 0.3 and total_modules > 0):
            risk_level, message = "high", "Apprenant en difficulté — intervention recommandée"
        elif high_lacunes >= 1 or medium_lacunes >= 1 or (avg_score < 60 and all_scores):
            risk_level, message = "medium", "Des lacunes détectées — révision ciblée recommandée"
        else:
            risk_level, message = "low", "Progression satisfaisante"

        # Per-domain mastery
        mastery_per_domain = {}
        for domain, scores in domain_scores.items():
            comp_rate = (domain_completed[domain] / domain_modules[domain]) if domain_modules.get(domain) else 0
            mastery_per_domain[domain] = compute_mastery(scores, comp_rate)

        # Overall mastery (used as default when an agent has no domain context)
        overall_mastery = compute_mastery(all_scores, completion_rate)

        report = {
            "user_id": user_id,
            "lacunes": lacunes,
            "risk_level": risk_level,
            "total_modules": total_modules,
            "completed_modules": completed_modules_count,
            "avg_score": round(avg_score, 2),
            "mastery_per_domain": mastery_per_domain,
            "overall_mastery": overall_mastery,
            "message": message,
            "generated_at": datetime.utcnow().isoformat(),
        }

        firebase_service.save_diagnostic(user_id, report)
        return report


diagnostic_agent = DiagnosticAgent()
