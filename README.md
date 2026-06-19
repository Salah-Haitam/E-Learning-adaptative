# Plateforme E-Learning Adaptative — PFA 2025-2026

Application web e-learning avec parcours adaptatif basé sur 3 agents IA (Diagnostic, Quiz, Recommandation) + chatbot pédagogique.

## Stack

- **Backend** : FastAPI (Python) + Firebase (Firestore + Realtime DB)
- **AI** : Claude API (quiz + chatbot) + sentence-transformers (recommandation)
- **Frontend** : HTML / CSS / JS / Bootstrap 5 + Chart.js
- **Auth** : JWT + bcrypt

## Structure

```
elearning/
├── main.py                     # Point d'entrée FastAPI
├── config/firebase_config.py   # Init Firebase (lazy)
├── core/                       # JWT, bcrypt, Pydantic settings
├── schemas/                    # Modèles Pydantic
├── api/                        # Routers FastAPI (auth, course, quiz, agent, chat...)
├── agents/                     # 3 agents IA + orchestrator
├── services/firebase_service.py
├── frontend/                   # HTML/CSS/JS/Bootstrap
├── tests/                      # 14 tests unitaires
└── data/sample_logs.json       # Données de démo
```

## Setup

1. **Variables d'environnement** : copier `.env` avec :
   - `FIREBASE_PROJECT_ID`, `FIREBASE_PRIVATE_KEY_ID`, `FIREBASE_PRIVATE_KEY`, `FIREBASE_CLIENT_EMAIL`, `FIREBASE_CLIENT_ID`
   - `JWT_SECRET_KEY` (chaîne aléatoire)
   - `ANTHROPIC_API_KEY` (clé Claude)

2. **Installation** :
   ```powershell
   pip install -r requirements.txt
   ```

3. **Lancer le serveur** :
   ```powershell
   uvicorn main:app --reload
   ```
   - API : http://localhost:8000
   - Docs : http://localhost:8000/docs
   - Frontend : http://localhost:8000/frontend/index.html

## Tests

```powershell
pytest tests/ -v
```

14 tests couvrant : auth (JWT + bcrypt), Agent Diagnostic, Agent Quiz (grading), Agent Recommandation.

## Endpoints clés

| Route | Méthode | Rôle |
|---|---|---|
| `/auth/register` | POST | Inscription |
| `/auth/login` | POST | Login → JWT |
| `/courses` | GET / POST | Liste / création cours |
| `/quiz/generate` | POST | Agent Quiz génère un quiz |
| `/quiz/submit` | POST | Soumet réponses + correction |
| `/agent/diagnostic/{user_id}` | POST | Lance Agent Diagnostic |
| `/agent/recommend/{user_id}` | POST | Lance Agent Recommandation |
| `/agent/run-pipeline/{user_id}` | POST | Orchestration complète |
| `/chat` | POST | Chatbot pédagogique (scope éducatif) |

## Architecture des Agents

1. **Agent Diagnostic** (`agents/diagnostic_agent.py`)
   - Lit logs Firebase + scores quiz
   - Identifie lacunes (gravity: low/medium/high)
   - Calcule risk_level (low/medium/high)

2. **Agent Quiz** (`agents/quiz_agent.py`)
   - Génère quiz via Claude API à partir du contenu du module
   - Adapte difficulté au profil
   - Corrige et fournit feedback explicatif

3. **Agent Recommandation** (`agents/recommendation_agent.py`)
   - Embeddings sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2)
   - Cosine similarity entre lacunes et modules
   - Retourne top-K modules avec score de pertinence

4. **Orchestrator** (`agents/orchestrator.py`)
   - Diagnostic → puis Quiz + Recommandation en parallèle

## Chatbot

Endpoint `/api/chat` — Claude API avec system prompt restrictif :
- Répond aux questions liées aux cours / apprentissage
- Refuse poliment toute question hors scope éducatif

## Comptes de démo

Créer manuellement via `/api/auth/register` :
- `apprenant@demo.com` / mdp / role: apprenant
- `formateur@demo.com` / mdp / role: formateur
- `admin@demo.com` / mdp / role: admin
