"""Measure the exact token cost of a single adaptive summary call."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from services.firebase_service import firebase_service
from agents.quiz_agent import quiz_agent
import anthropic
from core.config import settings


# Pick the first available module
courses = firebase_service.get_all_courses()
modules = firebase_service.get_modules(courses[0]["id"])
m = modules[0]
content = m.get("content", "")
print(f"Module: {m.get('title')}")
print(f"Content length: {len(content)} chars (truncated to 4000 in the prompt)")
print()

client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

for level in ("debutant", "intermediaire", "avance"):
    # Reuse the agent's actual prompt by calling generate_adaptive_summary, but capture token usage
    # Easier: replicate the call directly
    instructions = {
        "debutant": "L'apprenant est DÉBUTANT. Vocabulaire simple, analogies, 3 points clés, encouragement.",
        "intermediaire": "L'apprenant est INTERMÉDIAIRE. Synthèse structurée, vocabulaire technique correct, 1 erreur courante.",
        "avance": "L'apprenant est AVANCÉ. Style technique dense, edge cases, liens entre concepts, question d'approfondissement.",
    }
    prompt = f"""Tu vas produire un RÉSUMÉ PÉDAGOGIQUE adapté au niveau de l'apprenant pour le module ci-dessous.

Titre: {m.get('title','')}
Niveau de l'apprenant: {level}

CONSIGNE D'ADAPTATION:
{instructions[level]}

Format: phrase d'accroche + 3-5 bullets + mini-paragraphe final.

Contenu du module (extrait du PDF):
{content[:4000]}

Réponds UNIQUEMENT avec le résumé en français."""

    r = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=800,
        system="Tu es un assistant pédagogique qui résume des contenus de cours.",
        messages=[{"role": "user", "content": prompt}],
    )

    in_tok = r.usage.input_tokens
    out_tok = r.usage.output_tokens
    cost_usd = (in_tok * 1.0 + out_tok * 5.0) / 1_000_000

    print(f"=== Niveau: {level} ===")
    print(f"  Input tokens : {in_tok}")
    print(f"  Output tokens: {out_tok}")
    print(f"  Total tokens : {in_tok + out_tok}")
    print(f"  Cost USD     : ${cost_usd:.6f}")
    print(f"  Cost MAD ~   : {cost_usd * 10:.4f} MAD  (taux ~10 MAD/USD)")
    print()
