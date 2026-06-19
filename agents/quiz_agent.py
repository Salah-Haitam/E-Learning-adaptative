import json
from datetime import datetime
import anthropic
from core.config import settings

_SYSTEM = (
    "Tu es un assistant pédagogique expert en génération de quiz pour une plateforme e-learning. "
    "Tu génères des QCM basés sur le contenu d'un module de cours et tu adaptes la difficulté au niveau de l'apprenant. "
    "Tu réponds UNIQUEMENT avec un JSON valide, sans texte supplémentaire ni balises markdown."
)


_DIFFICULTY_INSTRUCTIONS = {
    "debutant": (
        "L'apprenant est DÉBUTANT.\n"
        "- Questions de DÉFINITION et de RECONNAISSANCE simples.\n"
        "- Une seule bonne réponse évidente, distracteurs clairement faux.\n"
        "- Vocabulaire simple, pas de pièges.\n"
        "- Le feedback explique le concept de base."
    ),
    "intermediaire": (
        "L'apprenant est INTERMÉDIAIRE.\n"
        "- Questions d'APPLICATION et de COMPRÉHENSION.\n"
        "- Distracteurs PLAUSIBLES qui testent les confusions courantes.\n"
        "- Petits scénarios ou exemples concrets.\n"
        "- Le feedback corrige les malentendus typiques."
    ),
    "avance": (
        "L'apprenant est AVANCÉ.\n"
        "- Questions d'ANALYSE, RAISONNEMENT et MISE EN SITUATION.\n"
        "- Distracteurs très subtils, parfois plusieurs réponses partiellement correctes.\n"
        "- Cas limites, edge cases, comparaisons fines entre concepts.\n"
        "- Le feedback approfondit les nuances et les implications."
    ),
}


class QuizAgent:
    def __init__(self):
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        return self._client

    def generate_quiz(self, module_title: str, module_content: str, user_level: str = "intermediaire", num_questions: int = 5) -> list:
        difficulty_block = _DIFFICULTY_INSTRUCTIONS.get(user_level, _DIFFICULTY_INSTRUCTIONS["intermediaire"])
        prompt = f"""Génère {num_questions} questions QCM pour le module suivant.

Titre: {module_title}
Niveau de l'apprenant: {user_level}

CONSIGNE D'ADAPTATION DE DIFFICULTÉ:
{difficulty_block}

Contenu (extrait):
{module_content[:2000]}

Réponds avec ce JSON exact:
{{
  "questions": [
    {{
      "id": "q1",
      "question": "...",
      "options": [
        {{"label": "A", "text": "..."}},
        {{"label": "B", "text": "..."}},
        {{"label": "C", "text": "..."}},
        {{"label": "D", "text": "..."}}
      ],
      "correct_answer": "A",
      "feedback": "Explication de la bonne réponse..."
    }}
  ]
}}"""

        response = self.client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=4000,
            system=_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text.strip()
        if "```" in raw:
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()

        data = json.loads(raw)
        questions = data["questions"]
        for i, q in enumerate(questions):
            q["id"] = f"q{i + 1}"
        return questions

    def generate_adaptive_summary(self, module_title: str, module_content: str, user_level: str = "intermediaire") -> str:
        """Generate a level-adapted summary of a module — used in place of a PDF preview."""
        instructions = {
            "debutant": (
                "L'apprenant est DÉBUTANT.\n"
                "- Utilise un vocabulaire SIMPLE et accessible.\n"
                "- Donne au moins UNE analogie de la vie courante.\n"
                "- Liste 3 points clés à retenir, en phrases courtes.\n"
                "- Termine par un encouragement bienveillant."
            ),
            "intermediaire": (
                "L'apprenant est INTERMÉDIAIRE.\n"
                "- Synthèse structurée : concepts clés, applications, points d'attention.\n"
                "- Vocabulaire technique correct mais expliqué quand nécessaire.\n"
                "- Mentionne 1 erreur courante à éviter."
            ),
            "avance": (
                "L'apprenant est AVANCÉ.\n"
                "- Style technique, dense, sans introduction superflue.\n"
                "- Mets en avant les nuances, edge cases, et liens avec d'autres concepts.\n"
                "- Suggère 1 question d'approfondissement à se poser."
            ),
        }
        block = instructions.get(user_level, instructions["intermediaire"])

        prompt = f"""Tu vas produire un RÉSUMÉ PÉDAGOGIQUE adapté au niveau de l'apprenant pour le module ci-dessous.

Titre: {module_title}
Niveau de l'apprenant: {user_level}

CONSIGNE D'ADAPTATION:
{block}

Format de sortie (markdown autorisé):
- Une phrase d'accroche (1 ligne)
- 3 à 5 points clés en bullet list
- Un mini-paragraphe final (2-3 phrases) avec ce qui doit être retenu

Contenu du module (extrait du PDF):
{module_content[:4000]}

Réponds UNIQUEMENT avec le résumé en français. Pas d'introduction du type "Voici un résumé".
"""

        response = self.client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=800,
            system="Tu es un assistant pédagogique qui résume des contenus de cours en s'adaptant au niveau de l'apprenant.",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text.strip()

    def grade_quiz(self, questions: list, answers: list) -> dict:
        answer_map = {a["question_id"]: a["answer"] for a in answers}
        details = []
        correct_count = 0

        for q in questions:
            user_answer = answer_map.get(q["id"], "")
            is_correct = user_answer == q["correct_answer"]
            if is_correct:
                correct_count += 1
            details.append({
                "question_id": q["id"],
                "correct": is_correct,
                "feedback": "Correct !" if is_correct else q["feedback"],
            })

        total = len(questions)
        return {
            "score": round(correct_count / total * 100, 2) if total > 0 else 0,
            "total_questions": total,
            "correct_answers": correct_count,
            "details": details,
            "generated_at": datetime.utcnow().isoformat(),
        }


quiz_agent = QuizAgent()
