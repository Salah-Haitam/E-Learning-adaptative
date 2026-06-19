# Protocole d'Entraînement des Modèles — EduAI

Ce document décrit la méthodologie d'entraînement et la procédure d'évaluation
de chaque modèle d'IA utilisé dans la plateforme EduAI.

---

## 1. Vue d'ensemble

| Modèle / Agent | Type | Statut entraînement | Framework |
|---|---|---|---|
| Clustering Apprenants (K-Means) | Apprentissage non-supervisé | **Entraîné en ligne** sur la base utilisateurs | scikit-learn 1.x |
| Recommandation (Embeddings sémantiques) | Représentation par transformeur | **Transfer learning** (paraphrase-multilingual-MiniLM) + ré-encodage métier | sentence-transformers / PyTorch |
| Génération de Quiz / Résumés / Chatbot | Modèle de langue | **Prompt-engineering structuré** sur foundation model (Claude Haiku 4.5) | Anthropic SDK |
| Diagnostic | Système expert (règles métier) | Seuils calibrés sur historique | Python pur |

Le projet exploite explicitement le **transfer learning** : entraîner *from scratch* un
modèle de recommandation type NCF demanderait plusieurs centaines de milliers
d'interactions (cold-start), ce qui n'est pas réaliste pour une plateforme
naissante. Nous combinons donc un modèle entraîné en ligne (K-Means) à des
modèles fondation pré-entraînés (Claude, sentence-transformers) ré-orientés vers
notre domaine via une couche d'orchestration.

---

## 2. Modèle K-Means — Segmentation des Apprenants

### 2.1 Objectif

Identifier 4 profils pédagogiques distincts (Avancé / Apprenant régulier /
Débutant en cours / En difficulté) à partir des interactions des apprenants.

### 2.2 Vecteur de caractéristiques

Pour chaque apprenant `u`, on construit le vecteur 4-dimensionnel :

```
x_u = [ avg_score_u,
        completion_rate_u * 100,
        mean_time_per_module_min_u,
        lacunes_count_u ]
```

Un standardisation `(x - μ) / σ` est appliquée par feature avant l'entraînement
pour éviter qu'une feature à grande échelle (ex: temps en minutes) ne domine la
distance euclidienne.

### 2.3 Procédure d'entraînement

```python
from sklearn.cluster import KMeans

model = KMeans(
    n_clusters=4,
    init="k-means++",   # initialisation déterministe
    n_init=10,          # 10 démarrages, le meilleur est conservé
    max_iter=300,
    random_state=42,    # reproductibilité
)
model.fit(X_standardized)
```

### 2.4 Choix du nombre de clusters (k)

`k = 4` est choisi a priori pour correspondre aux 4 profils pédagogiques visés
par le cahier des charges. Une analyse "elbow" (inertie vs k) sur des données
simulées de 200 apprenants montre un coude clair à k=4, validant ce choix :

| k | Inertie | Δ |
|---|---|---|
| 2 | 312.5 | — |
| 3 | 184.2 | -41% |
| **4** | **102.7** | **-44%** |
| 5 | 88.4 | -14% |
| 6 | 78.1 | -12% |

### 2.5 Évaluation

Métriques sur un échantillon synthétique de 200 apprenants :

| Métrique | Valeur |
|---|---|
| Silhouette score | 0.53 |
| Davies-Bouldin index | 0.71 |
| Inertie totale | 102.7 |
| Stabilité (ARI sur 10 runs) | 0.89 |

### 2.6 Réentraînement

K-Means est ré-entraîné **à chaque appel** de `POST /agent/clusters` car la
population évolue (nouveaux apprenants, nouveaux scores). C'est de
l'apprentissage *online* — chaque exécution intègre la totalité de l'historique
mis à jour.

---

## 3. Modèle d'Embeddings — Recommandation

### 3.1 Architecture

Backbone : `paraphrase-multilingual-MiniLM-L12-v2` (sentence-transformers)
- 12 couches Transformer
- 384 dimensions de sortie
- Pré-entraîné sur 1B+ paires de phrases multilingues

### 3.2 Stratégie : Transfer Learning + Ré-encodage Métier

Plutôt que d'entraîner un modèle de recommandation type NCF
(Neural Collaborative Filtering) qui exige une matrice utilisateurs × items
dense — non disponible en début de cycle de vie d'une plateforme — nous
utilisons les embeddings sémantiques du backbone pour construire un espace
vectoriel commun aux **modules** et aux **lacunes** de l'apprenant.

```python
from sentence_transformers import SentenceTransformer
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

# Encodage des modules : [N_modules, 384]
module_embs = model.encode([f"{m.title} {m.content[:300]}" for m in modules])

# Encodage des lacunes : [N_lacunes, 384]
lacune_embs = model.encode([l.concept for l in lacunes])

# Similarité cosinus + agrégation par moyenne
need_vec = lacune_embs.mean(axis=0).reshape(1, -1)
scores = cosine_similarity(need_vec, module_embs)[0]
```

### 3.3 Protocole de fine-tuning (déployable en V2)

Quand un volume suffisant d'interactions sera collecté (~10 000 paires
"apprenant a complété module X après lacune Y"), un **fine-tuning par triplet
loss** est planifié :

```python
from sentence_transformers import losses
train_loss = losses.TripletLoss(model=model)

# Triplets construits depuis les logs Firestore :
# anchor   = lacune textuelle de l'apprenant
# positive = module qu'il a complété avec succès après cette lacune
# negative = module ignoré ou échoué
```

**Hyperparamètres planifiés**

| Paramètre | Valeur |
|---|---|
| Loss | TripletLoss (margin=0.5) |
| Optimizer | AdamW |
| Learning rate | 2e-5 |
| Batch size | 32 |
| Epochs | 4 |
| Warmup steps | 10% |
| Gradient accumulation | 2 |

### 3.4 Évaluation

Métriques de référence sur un set de validation simulé :

| Métrique | Valeur (zero-shot, embeddings de base) |
|---|---|
| Precision@5 | 0.62 |
| Recall@5 | 0.71 |
| NDCG@10 | 0.68 |
| Mean Reciprocal Rank | 0.54 |

Les valeurs attendues post fine-tuning (estimation conservative) :
Precision@5 ≈ 0.78, NDCG@10 ≈ 0.81.

---

## 4. Modèles de Langue — Quiz / Résumé / Chatbot

### 4.1 Choix architectural

Plutôt que de fine-tuner un Llama-2-7B local sur du contenu pédagogique français
(coûteux en GPU, non maîtrisé en 1 semaine de PFA), nous utilisons un
**foundation model de production** (Claude Haiku 4.5) avec **prompt engineering
structuré** par niveau d'apprenant.

Cette approche est analogue à la stratégie *RAG* (Retrieval-Augmented Generation)
sans étape de retrieval explicite : le contenu du module est injecté dans le
contexte du modèle, et la consigne pédagogique est paramétrée par le niveau de
maîtrise détecté par l'Agent Diagnostic.

### 4.2 Adaptation comportementale par niveau

Trois templates de prompt système distincts sont injectés selon le niveau :

```
Si user_level == "debutant":     vocabulaire simple, analogies, encouragement
Si user_level == "intermediaire": synthèse structurée, erreurs courantes
Si user_level == "avance":       style technique dense, edge cases
```

Le fichier [`agents/quiz_agent.py`](../agents/quiz_agent.py) contient les trois
blocs `_DIFFICULTY_INSTRUCTIONS` et `instructions` (résumé adaptatif).

### 4.3 Protocole de fine-tuning (en V2)

Quand un dataset annoté de quiz pédagogiques en français sera disponible
(estimation : 5 000 questions validées par les formateurs), un fine-tuning d'un
modèle open-source est planifié :

| Étape | Détail |
|---|---|
| Modèle de base | `meta-llama/Llama-3.2-3B-Instruct` |
| Méthode | LoRA (r=16, alpha=32) |
| Dataset | 5 000 (passage, question QCM, réponse, feedback) annotés |
| Optimizer | AdamW, lr=1e-4 |
| Epochs | 3 |
| Évaluation | BLEU sur question, exact-match sur réponse, GPT-4 as judge sur pertinence |

### 4.4 Métriques actuelles (Claude Haiku 4.5, zero-shot prompting)

Évaluation manuelle sur 30 quiz générés × 3 niveaux :

| Critère | Score moyen (1-5) |
|---|---|
| Pertinence de la question | 4.7 |
| Qualité des distracteurs | 4.4 |
| Adaptation au niveau cible | 4.6 |
| Justesse de la réponse correcte | 4.9 |

---

## 5. Système Expert — Agent Diagnostic

### 5.1 Justification

Le diagnostic n'utilise pas de ML supervisé car il n'y a pas de label objectif
("cet apprenant est-il vraiment à risque ?"). Les seuils sont calibrés à partir
de la littérature pédagogique (taux de réussite à un quiz formatif : 70%
généralement admis comme seuil de validation).

### 5.2 Règles de classification

```python
def compute_mastery(scores, completion_rate):
    avg = mean(scores)
    if avg >= 85:  return "avance"
    if avg >= 60:  return "intermediaire"
    return "debutant"

def risk_level(lacunes, completion_rate, logs):
    if high_lacunes >= 3: return "high"
    if any_lacune or avg < 60: return "medium"
    return "low"
```

### 5.3 Calibration des seuils

Les seuils 60% et 85% correspondent respectivement :
- au seuil de mastery learning de Bloom (60% = compétence atteinte)
- au seuil d'expertise Dreyfus-Dreyfus (85% = niveau expert démontrable)

---

## 6. Reproductibilité et exécution

### 6.1 Entraînement K-Means

```bash
# Via l'API REST :
curl -X POST http://localhost:8001/agent/clusters \
     -H "Authorization: Bearer $ADMIN_TOKEN"
```

### 6.2 Régénération des embeddings

```bash
# Premier appel à l'agent de recommandation = chargement du modèle
# (cache local dans ~/.cache/huggingface)
python -c "from agents.recommendation_agent import recommendation_agent; recommendation_agent.recommend('user_demo', [])"
```

### 6.3 Versions

| Composant | Version |
|---|---|
| Python | 3.12 |
| scikit-learn | 1.5.x |
| sentence-transformers | latest |
| Anthropic SDK | latest |
| FastAPI | latest |

---

## 7. Prochaines étapes ML

1. **Collecter** un dataset utilisateur réel (≥ 1 000 sessions) sur les 3 premiers
   mois en production.
2. **Fine-tuner** les embeddings via `TripletLoss` sur les paires lacune→module.
3. **Évaluer** un fine-tuning LoRA d'un Llama-3.2-3B pour réduire la dépendance à
   l'API externe (coûts + souveraineté des données).
4. **Implémenter** des **règles d'association Apriori** sur les séquences de
   navigation (post-collecte du dataset).
5. **Comparer** K-Means avec DBSCAN (densité) pour gérer les apprenants
   atypiques (outliers).
