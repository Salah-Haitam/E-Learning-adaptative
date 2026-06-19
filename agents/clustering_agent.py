"""Clustering Agent — segments learners into pedagogical profiles using K-Means.

Feature vector per learner:
    [avg_score, completion_rate, mean_time_per_module_min, lacunes_count]

Clusters are interpreted post-hoc by inspecting their centroids:
    - "Avancé"            : avg_score haut + completion haut
    - "Apprenant régulier": scores moyens + completion correcte
    - "Débutant en cours" : completion faible + scores moyens
    - "En difficulté"     : avg_score bas + lacunes élevées
"""
from datetime import datetime
import numpy as np
from services.firebase_service import firebase_service
from agents.diagnostic_agent import compute_mastery


PROFILE_LABELS = {
    "high_perf": "Avancé",
    "steady":    "Apprenant régulier",
    "starting":  "Débutant en cours",
    "struggle":  "En difficulté",
}


class ClusteringAgent:
    """K-Means clustering trained on the live learner population each call."""

    def __init__(self, n_clusters: int = 4, random_state: int = 42):
        self.n_clusters = n_clusters
        self.random_state = random_state

    def _build_features(self) -> tuple[list[dict], np.ndarray]:
        """Build the (users, X) feature matrix from Firestore."""
        users = [u for u in firebase_service.get_all_users() if u.get("role") == "apprenant"]
        courses = firebase_service.get_all_courses()

        rows = []
        for u in users:
            uid = u["uid"]
            scores = []
            completed = 0
            total_modules = 0
            time_seconds = 0
            lacunes = 0

            for c in courses:
                modules = firebase_service.get_modules(c["id"])
                progress = firebase_service.get_progress(uid, c["id"]) or {}
                user_completed = progress.get("completed_modules", [])
                time_seconds += progress.get("total_time_seconds", 0)
                total_modules += len(modules)
                completed += len(user_completed)

                for m in modules:
                    qr = firebase_service.get_quiz_result_for_module(uid, m["id"])
                    if qr:
                        s = qr.get("score", 0)
                        scores.append(s)
                        if s < 60:
                            lacunes += 1

            avg_score = sum(scores) / len(scores) if scores else 0
            completion_rate = (completed / total_modules) if total_modules > 0 else 0
            mean_time_min = (time_seconds / 60 / max(1, completed)) if completed else 0
            mastery = compute_mastery(scores, completion_rate)

            rows.append({
                "user": u,
                "avg_score": avg_score,
                "completion_rate": completion_rate,
                "mean_time_min": mean_time_min,
                "lacunes_count": lacunes,
                "n_quizzes": len(scores),
                "mastery_level": mastery["level"],
            })

        if not rows:
            return [], np.empty((0, 4))

        X = np.array([
            [r["avg_score"], r["completion_rate"] * 100, r["mean_time_min"], r["lacunes_count"]]
            for r in rows
        ], dtype=float)

        # Standardize so all features contribute equally
        mu = X.mean(axis=0)
        sigma = X.std(axis=0)
        sigma[sigma == 0] = 1.0
        X_std = (X - mu) / sigma

        return rows, X_std

    def _label_clusters(self, centroids: np.ndarray) -> list[str]:
        """Heuristic labelling of K-Means centroids based on their feature profile.

        centroids columns (standardized): [avg_score, completion%, mean_time_min, lacunes_count]
        Higher avg_score + completion = high_perf
        High lacunes + low avg_score = struggle
        Low completion + neutral score = starting
        Neutral = steady
        """
        labels = []
        for c in centroids:
            score_z, completion_z, time_z, lacunes_z = c
            if score_z > 0.5 and completion_z > 0.0:
                labels.append("high_perf")
            elif lacunes_z > 0.5 or score_z < -0.5:
                labels.append("struggle")
            elif completion_z < -0.3:
                labels.append("starting")
            else:
                labels.append("steady")
        return labels

    def cluster(self) -> dict:
        from sklearn.cluster import KMeans

        rows, X = self._build_features()
        if len(rows) == 0:
            return {
                "n_users": 0,
                "n_clusters": 0,
                "clusters": [],
                "users": [],
                "generated_at": datetime.utcnow().isoformat(),
            }

        # Use the smaller of: requested k, number of users
        k = min(self.n_clusters, len(rows))
        # n_init=10 reproduces sklearn default behavior even if version differs
        model = KMeans(n_clusters=k, random_state=self.random_state, n_init=10)
        cluster_ids = model.fit_predict(X)
        centroid_labels = self._label_clusters(model.cluster_centers_)

        users_out = []
        for r, cid in zip(rows, cluster_ids):
            u = r["user"]
            users_out.append({
                "uid": u["uid"],
                "full_name": u.get("full_name", u.get("email", "?")),
                "email": u.get("email", ""),
                "cluster_id": int(cid),
                "cluster_label": PROFILE_LABELS[centroid_labels[cid]],
                "avg_score": round(r["avg_score"], 1),
                "completion_rate": round(r["completion_rate"] * 100, 1),
                "lacunes_count": r["lacunes_count"],
                "mastery_level": r["mastery_level"],
                "n_quizzes": r["n_quizzes"],
            })

        # Aggregate per cluster
        clusters = []
        for cid in range(k):
            members = [u for u in users_out if u["cluster_id"] == cid]
            clusters.append({
                "cluster_id": cid,
                "label": PROFILE_LABELS[centroid_labels[cid]],
                "size": len(members),
                "centroid_z": [round(float(v), 3) for v in model.cluster_centers_[cid]],
                "avg_score_avg": round(np.mean([u["avg_score"] for u in members]), 1) if members else 0,
                "completion_avg": round(np.mean([u["completion_rate"] for u in members]), 1) if members else 0,
            })

        result = {
            "n_users": len(rows),
            "n_clusters": k,
            "feature_names": ["avg_score", "completion_rate_pct", "mean_time_per_module_min", "lacunes_count"],
            "clusters": clusters,
            "users": users_out,
            "inertia": float(model.inertia_),
            "generated_at": datetime.utcnow().isoformat(),
        }
        firebase_service.save_clustering(result)
        return result


clustering_agent = ClusteringAgent()
