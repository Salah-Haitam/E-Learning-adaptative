from datetime import datetime
import numpy as np
from services.firebase_service import firebase_service


# Difficulty-based weighting was removed: the platform adapts content per learner via the
# adaptive summary + adaptive quiz prompts, so every module is "the right difficulty" for any
# learner. Recommendations are therefore based purely on semantic similarity to lacunes.


class RecommendationAgent:
    def __init__(self):
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
        return self._model

    def recommend(self, user_id: str, lacunes: list, top_k: int = 5, user_level: str = "intermediaire", mastery_per_domain: dict | None = None) -> dict:
        from sklearn.metrics.pairwise import cosine_similarity

        courses = firebase_service.get_all_courses()
        course_domain = {c["id"]: c.get("domain", "general") for c in courses}
        all_modules = []
        for course in courses:
            for m in firebase_service.get_modules(course["id"]):
                m["course_id"] = course["id"]
                m["course_title"] = course.get("title", "")
                m["domain"] = course.get("domain", "general")
                all_modules.append(m)

        empty_result = {
            "user_id": user_id,
            "recommendations": [],
            "user_level": user_level,
            "generated_at": datetime.utcnow().isoformat(),
        }

        if not lacunes or not all_modules:
            firebase_service.save_recommendations(user_id, empty_result)
            return empty_result

        # Use high/medium lacunes first, fall back to all if none
        priority = [l for l in lacunes if l.get("gravity") in ("high", "medium")] or lacunes[:3]
        lacune_texts = [l.get("concept") or l.get("module_title", "") for l in priority]

        module_texts = [f"{m['title']} {m.get('content', '')[:300]}" for m in all_modules]

        lacune_embs = self.model.encode(lacune_texts)
        module_embs = self.model.encode(module_texts)

        need_vec = np.mean(lacune_embs, axis=0).reshape(1, -1)
        sim_scores = cosine_similarity(need_vec, module_embs)[0]

        lacune_ids = {l["module_id"] for l in lacunes}
        mastery_per_domain = mastery_per_domain or {}

        scored = []
        for i, m in enumerate(all_modules):
            if m["id"] in lacune_ids:
                continue
            similarity = float(sim_scores[i])
            scored.append((m, similarity))

        scored.sort(key=lambda x: x[1], reverse=True)

        recommendations = []
        for m, sim in scored[:top_k]:
            recommendations.append({
                "module_id": m["id"],
                "course_id": m["course_id"],
                "title": m.get("title", ""),
                "domain": m.get("domain", "general"),
                "similarity_score": round(sim, 4),
                "reason": f"Pertinent pour combler vos lacunes — similarité {round(sim * 100, 1)}%",
            })

        result = {
            "user_id": user_id,
            "recommendations": recommendations,
            "user_level": user_level,
            "generated_at": datetime.utcnow().isoformat(),
        }
        firebase_service.save_recommendations(user_id, result)
        return result


recommendation_agent = RecommendationAgent()
