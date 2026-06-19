"""Seed several courses + modules under the formateur@demo.com account.

Each module is created WITHOUT a PDF — the formateur will upload PDFs manually
through the UI (which will extract text and replace the placeholder content).

Usage:
    python scripts/seed_courses.py
"""
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv()

from services.firebase_service import firebase_service


FORMATEUR_EMAIL = "formateur@demo.com"

# Each course: title, description, domain, list of weeks (each week = list of modules)
COURSES = [
    {
        "title": "Python pour Data Science",
        "description": "Maîtrisez Python avec un focus sur l'analyse de données : NumPy, Pandas, Matplotlib.",
        "domain": "data science",
        "weeks": [
            [  # Week 1
                {"title": "Variables et types de données", "minutes": 25},
                {"title": "Boucles et conditions", "minutes": 30},
            ],
            [  # Week 2
                {"title": "Fonctions et modules", "minutes": 35},
                {"title": "Introduction à NumPy", "minutes": 40},
            ],
            [  # Week 3
                {"title": "Manipulation de DataFrames Pandas", "minutes": 45},
                {"title": "Visualisation avec Matplotlib", "minutes": 35},
            ],
        ],
    },
    {
        "title": "Machine Learning Fondamentaux",
        "description": "Concepts essentiels du ML : régression, classification, évaluation des modèles.",
        "domain": "machine learning",
        "weeks": [
            [
                {"title": "Introduction au Machine Learning", "minutes": 30},
                {"title": "Régression Linéaire", "minutes": 40},
            ],
            [
                {"title": "Classification avec K-NN", "minutes": 35},
                {"title": "Arbres de décision", "minutes": 40},
            ],
            [
                {"title": "Métriques d'évaluation", "minutes": 30},
                {"title": "Cross-validation et overfitting", "minutes": 35},
            ],
        ],
    },
    {
        "title": "Statistiques Appliquées",
        "description": "Bases statistiques pour la data science : distributions, tests d'hypothèses, inférence.",
        "domain": "mathematiques",
        "weeks": [
            [
                {"title": "Statistiques descriptives", "minutes": 30},
                {"title": "Distributions de probabilités", "minutes": 35},
            ],
            [
                {"title": "Tests d'hypothèses", "minutes": 40},
                {"title": "Intervalles de confiance", "minutes": 30},
            ],
        ],
    },
    {
        "title": "Bases de Données SQL",
        "description": "Apprenez à interroger et concevoir des bases de données relationnelles.",
        "domain": "bases de donnees",
        "weeks": [
            [
                {"title": "Introduction au SQL", "minutes": 25},
                {"title": "Requêtes SELECT et filtres", "minutes": 30},
            ],
            [
                {"title": "Jointures (JOIN)", "minutes": 40},
                {"title": "Agrégations et GROUP BY", "minutes": 35},
            ],
        ],
    },
]


def main():
    formateur = firebase_service.get_user_by_email(FORMATEUR_EMAIL)
    if not formateur:
        print(f"ERROR: User {FORMATEUR_EMAIL} not found. Register that account first.")
        return
    formateur_uid = formateur["uid"]
    print(f"Formateur uid : {formateur_uid}")
    print()

    total_courses = 0
    total_modules = 0

    for course_def in COURSES:
        course_data = {
            "title": course_def["title"],
            "description": course_def["description"],
            "domain": course_def["domain"],
            "difficulty": "intermediaire",  # legacy field, ignored by the UI
            "tags": [],
            "thumbnail_url": None,
            "created_by": formateur_uid,
            "created_at": datetime.utcnow().isoformat(),
        }
        course = firebase_service.create_course(course_data)
        total_courses += 1
        print(f"+ Cours créé : {course['title']}  (id={course['id']})")

        order_counter = 1
        for week_idx, week_modules in enumerate(course_def["weeks"], start=1):
            for mod_def in week_modules:
                module_data = {
                    "title": mod_def["title"],
                    # Placeholder content — will be replaced when formateur uploads a PDF
                    "content": f"[Module en attente de PDF] {mod_def['title']} — Le contenu sera enrichi automatiquement par l'extraction du PDF importé par le formateur.",
                    "order": order_counter,
                    "week": week_idx,
                    "estimated_minutes": mod_def["minutes"],
                    "difficulty": "intermediaire",  # legacy
                    "prerequisites": [],
                    "tags": [],
                    "video_url": None,
                    "pdf_url": None,
                    "course_id": course["id"],
                    "created_at": datetime.utcnow().isoformat(),
                }
                m = firebase_service.create_module(course["id"], module_data)
                total_modules += 1
                print(f"    Sem.{week_idx} #{order_counter} : {m['title']}  ({mod_def['minutes']} min)")
                order_counter += 1
        print()

    print("=" * 60)
    print(f"DONE — {total_courses} cours créés, {total_modules} modules créés")
    print("=" * 60)
    print(f"  Tous attribués à : {FORMATEUR_EMAIL}")
    print(f"  Aucun PDF encore — le formateur peut les uploader depuis l'UI")
    print(f"  (Utilise le bouton ⬆ icône upload à côté de chaque module)")


if __name__ == "__main__":
    main()
