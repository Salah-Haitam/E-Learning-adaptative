"""
Pré-calcule les embeddings des cours externes pour la recommandation par lacunes.

Usage:
    python scripts/precompute_external_embeddings.py

Sortie:
    data/external_courses_embeddings.npy  (matrice float32, shape: [N, 384])
"""
import json
import sys
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent.parent
COURSES_FILE = ROOT / "data" / "external_courses.json"
EMBEDDINGS_FILE = ROOT / "data" / "external_courses_embeddings.npy"


def build_text(course: dict) -> str:
    """Concatène les champs sémantiquement riches pour l'encoder."""
    skills = " ".join(course.get("skills", []))
    return (
        f"{course['title']}. "
        f"{course.get('description', '')} "
        f"Domaine: {course.get('domain', '')}. "
        f"Compétences: {skills}."
    )


def main() -> int:
    if not COURSES_FILE.exists():
        print(f"[ERREUR] Fichier introuvable: {COURSES_FILE}", file=sys.stderr)
        return 1

    print(f"[1/4] Chargement {COURSES_FILE.name}...")
    with COURSES_FILE.open(encoding="utf-8") as f:
        courses = json.load(f)
    print(f"      {len(courses)} cours chargés")

    print("[2/4] Construction des textes...")
    texts = [build_text(c) for c in courses]
    print(f"      Exemple: {texts[0][:120]}...")

    print("[3/4] Chargement du modèle all-MiniLM-L6-v2 (premier appel: ~80MB téléchargé)...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("[4/4] Encodage de tous les cours...")
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)

    np.save(EMBEDDINGS_FILE, embeddings)
    print(f"\n[OK] Embeddings sauvegardés: {EMBEDDINGS_FILE}")
    print(f"     Shape: {embeddings.shape} dtype={embeddings.dtype}")
    print(f"     Taille fichier: {EMBEDDINGS_FILE.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
