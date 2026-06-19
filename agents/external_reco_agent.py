"""
Agent de recommandation de cours EXTERNES (Coursera, edX, MIT...).

- Charge un dataset curé (data/external_courses.json) + embeddings pré-calculés.
- Recommande par similarité cosinus aux lacunes de l'apprenant.
- Génère du contenu pédagogique adaptatif (Claude) pour visualiser le cours
  SANS sortir de la plateforme.
"""
import json
from datetime import datetime
from pathlib import Path

import anthropic
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from core.config import settings


_ROOT = Path(__file__).resolve().parent.parent
_COURSES_FILE = _ROOT / "data" / "external_courses.json"
_EMBEDDINGS_FILE = _ROOT / "data" / "external_courses_embeddings.npy"


_LEVEL_INSTRUCTIONS = {
    "debutant": (
        "L'apprenant est DÉBUTANT.\n"
        "- Vocabulaire simple, analogies du quotidien.\n"
        "- Définir CHAQUE terme technique entre parenthèses la première fois.\n"
        "- Bullet lists courtes, pas de paragraphes denses.\n"
        "- Encourager : ce cours est ACCESSIBLE même sans bagage."
    ),
    "intermediaire": (
        "L'apprenant est INTERMÉDIAIRE.\n"
        "- Vocabulaire technique correct, sans sur-définir.\n"
        "- Comparer avec ce qu'il connaît probablement déjà.\n"
        "- Mentionner 1-2 prérequis explicites s'il y en a.\n"
        "- Mettre en avant les COMPÉTENCES PRATIQUES qu'il va gagner."
    ),
    "avance": (
        "L'apprenant est AVANCÉ.\n"
        "- Style dense, technique, va droit au but.\n"
        "- Souligner les nuances, edge cases, comparaisons fines avec d'autres approches.\n"
        "- Mentionner les architectures / techniques de pointe couvertes.\n"
        "- Suggérer comment ALLER PLUS LOIN après le cours."
    ),
}


class ExternalRecoAgent:
    def __init__(self):
        self._courses = None
        self._embeddings = None
        self._sentence_model = None
        self._claude_client = None

    @property
    def courses(self) -> list:
        if self._courses is None:
            with _COURSES_FILE.open(encoding="utf-8") as f:
                self._courses = json.load(f)
        return self._courses

    @property
    def embeddings(self) -> np.ndarray:
        if self._embeddings is None:
            self._embeddings = np.load(_EMBEDDINGS_FILE)
        return self._embeddings

    @property
    def sentence_model(self):
        if self._sentence_model is None:
            from sentence_transformers import SentenceTransformer
            self._sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
        return self._sentence_model

    @property
    def claude(self):
        if self._claude_client is None:
            self._claude_client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        return self._claude_client

    def get_course(self, course_id: str) -> dict | None:
        for c in self.courses:
            if c["id"] == course_id:
                return c
        return None

    def recommend(
        self,
        user_id: str,
        lacunes: list,
        top_k: int = 6,
        user_level: str = "intermediaire",
    ) -> dict:
        """Recommande des cours externes par similarité aux lacunes."""
        empty_result = {
            "user_id": user_id,
            "user_level": user_level,
            "recommendations": [],
            "generated_at": datetime.utcnow().isoformat(),
        }

        if not lacunes:
            return empty_result

        # Priorité aux lacunes high/medium, sinon top 3
        priority = [l for l in lacunes if l.get("gravity") in ("high", "medium")] or lacunes[:3]
        lacune_texts = [
            f"{l.get('concept') or l.get('module_title', '')} {l.get('domain', '')}".strip()
            for l in priority
            if l.get("concept") or l.get("module_title")
        ]
        if not lacune_texts:
            return empty_result

        lacune_embs = self.sentence_model.encode(
            lacune_texts, convert_to_numpy=True, normalize_embeddings=True
        )
        need_vec = np.mean(lacune_embs, axis=0).reshape(1, -1)
        sim_scores = cosine_similarity(need_vec, self.embeddings)[0]

        # Indices triés par similarité décroissante
        top_idx = np.argsort(sim_scores)[::-1][:top_k]

        recommendations = []
        for i in top_idx:
            c = self.courses[int(i)]
            sim = float(sim_scores[int(i)])
            recommendations.append({
                "course_id": c["id"],
                "title": c["title"],
                "institution": c["institution"],
                "platform": c["platform"],
                "domain": c["domain"],
                "difficulty": c["difficulty"],
                "duration_hours": c["duration_hours"],
                "rating": c["rating"],
                "skills": c["skills"][:5],
                "url": c["url"],
                "description": c["description"],
                "similarity_score": round(sim, 4),
                "match_percentage": round(sim * 100, 1),
                "reason": self._reason_text(c, sim, priority),
            })

        return {
            "user_id": user_id,
            "user_level": user_level,
            "based_on_lacunes": [l.get("concept") or l.get("module_title", "") for l in priority],
            "recommendations": recommendations,
            "generated_at": datetime.utcnow().isoformat(),
        }

    @staticmethod
    def _reason_text(course: dict, similarity: float, lacunes: list) -> str:
        lac_concepts = [l.get("concept") or l.get("module_title", "") for l in lacunes[:2]]
        lac_str = " et ".join(c for c in lac_concepts if c) or "vos points faibles"
        return (
            f"Ce cours de {course['institution']} traite directement de {lac_str} "
            f"(correspondance {round(similarity * 100, 1)}%)."
        )

    def generate_overview(
        self,
        course_id: str,
        user_level: str = "intermediaire",
        lacunes: list | None = None,
    ) -> dict:
        """Génère un contenu pédagogique adaptatif pour visualiser le cours INTERNE."""
        course = self.get_course(course_id)
        if not course:
            raise ValueError(f"Cours externe introuvable: {course_id}")

        level_block = _LEVEL_INSTRUCTIONS.get(user_level, _LEVEL_INSTRUCTIONS["intermediaire"])
        lacunes = lacunes or []
        lacune_concepts = [l.get("concept") or l.get("module_title", "") for l in lacunes[:3]]
        lacune_block = (
            f"Lacunes identifiées de l'apprenant: {', '.join(c for c in lacune_concepts if c)}.\n"
            "Mets en avant DANS l'aperçu pourquoi ce cours adresse ces lacunes spécifiques."
            if lacune_concepts
            else "Aucune lacune spécifique : présente le cours de façon générale."
        )

        prompt = f"""Tu vas produire un APERÇU PÉDAGOGIQUE INTERNE pour le cours externe ci-dessous.
L'apprenant ne pourra PAS visiter le site externe : ton aperçu DOIT lui permettre d'avoir une vue claire du cours.

INFORMATIONS DU COURS:
- Titre: {course['title']}
- Institution: {course['institution']}
- Plateforme: {course['platform']}
- Difficulté: {course['difficulty']}
- Durée estimée: {course['duration_hours']}h
- Compétences: {', '.join(course['skills'])}
- Description officielle: {course['description']}

NIVEAU DE L'APPRENANT: {user_level}
{lacune_block}

CONSIGNE D'ADAPTATION:
{level_block}

FORMAT DE SORTIE (markdown autorisé):

## 🎯 À qui s'adresse ce cours
[2-3 phrases sur le profil idéal]

## 📚 Ce que tu vas apprendre
[5-7 points concrets — compétences acquises]

## 🗺️ Programme détaillé
[Plan en 4-6 modules/sections, avec 1 phrase descriptive par module]

## 🛠️ Prérequis
[Liste réaliste — pour quelqu'un de niveau {user_level}]

## 💡 Pourquoi ce cours pour TOI
[2-3 phrases personnalisées qui font le lien avec les lacunes/profil]

## ⏱️ Plan d'étude suggéré
[Suggestion concrète : X heures/semaine pendant Y semaines]

Réponds UNIQUEMENT avec l'aperçu en français. Pas d'intro du type "Voici un aperçu".
"""

        response = self.claude.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2000,
            system="Tu es un conseiller pédagogique qui présente des cours externes de façon adaptée à chaque apprenant.",
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.content[0].text.strip()

        return {
            "course_id": course_id,
            "course": course,
            "user_level": user_level,
            "content": content,
            "generated_at": datetime.utcnow().isoformat(),
        }


external_reco_agent = ExternalRecoAgent()
