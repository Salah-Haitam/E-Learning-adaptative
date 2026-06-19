import uuid
from datetime import datetime
from config.firebase_config import firestore_client, realtime_db
from firebase_admin import firestore as fs


class FirebaseService:

    # ── Users ──────────────────────────────────────────────
    def get_user(self, user_id: str) -> dict | None:
        doc = firestore_client.collection("users").document(user_id).get()
        return doc.to_dict() if doc.exists else None

    def get_user_by_email(self, email: str) -> dict | None:
        docs = firestore_client.collection("users").where("email", "==", email).get()
        for doc in docs:
            data = doc.to_dict()
            data["uid"] = doc.id
            return data
        return None

    def create_user(self, user_id: str, data: dict) -> dict:
        firestore_client.collection("users").document(user_id).set(data)
        return data

    def update_user(self, user_id: str, data: dict):
        firestore_client.collection("users").document(user_id).update(data)

    def delete_user(self, user_id: str):
        firestore_client.collection("users").document(user_id).delete()

    def get_all_users(self) -> list:
        docs = firestore_client.collection("users").get()
        result = []
        for doc in docs:
            data = doc.to_dict()
            data["uid"] = doc.id
            result.append(data)
        return result

    # ── Courses ────────────────────────────────────────────
    def get_all_courses(self) -> list:
        docs = firestore_client.collection("courses").get()
        result = []
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            result.append(data)
        return result

    def get_course(self, course_id: str) -> dict | None:
        doc = firestore_client.collection("courses").document(course_id).get()
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        return None

    def create_course(self, data: dict) -> dict:
        doc_ref = firestore_client.collection("courses").document()
        data["id"] = doc_ref.id
        doc_ref.set(data)
        return data

    def update_course(self, course_id: str, data: dict):
        firestore_client.collection("courses").document(course_id).update(data)

    def delete_course(self, course_id: str):
        firestore_client.collection("courses").document(course_id).delete()

    # ── Modules ────────────────────────────────────────────
    def get_modules(self, course_id: str) -> list:
        docs = (firestore_client.collection("courses")
                .document(course_id).collection("modules")
                .order_by("order").get())
        result = []
        for doc in docs:
            data = doc.to_dict()
            data["id"] = doc.id
            result.append(data)
        return result

    def get_module(self, course_id: str, module_id: str) -> dict | None:
        doc = (firestore_client.collection("courses")
               .document(course_id).collection("modules")
               .document(module_id).get())
        if doc.exists:
            data = doc.to_dict()
            data["id"] = doc.id
            return data
        return None

    def create_module(self, course_id: str, data: dict) -> dict:
        doc_ref = (firestore_client.collection("courses")
                   .document(course_id).collection("modules").document())
        data["id"] = doc_ref.id
        doc_ref.set(data)
        return data

    def update_module(self, course_id: str, module_id: str, data: dict):
        (firestore_client.collection("courses")
         .document(course_id).collection("modules")
         .document(module_id).update(data))

    def delete_module(self, course_id: str, module_id: str):
        (firestore_client.collection("courses")
         .document(course_id).collection("modules")
         .document(module_id).delete())

    # ── Progress ───────────────────────────────────────────
    def get_progress(self, user_id: str, course_id: str) -> dict | None:
        doc = firestore_client.collection("progress").document(f"{user_id}_{course_id}").get()
        return doc.to_dict() if doc.exists else None

    def get_all_progress(self, user_id: str) -> list:
        docs = firestore_client.collection("progress").where("user_id", "==", user_id).get()
        return [doc.to_dict() for doc in docs]

    def upsert_progress(self, user_id: str, course_id: str, data: dict):
        firestore_client.collection("progress").document(f"{user_id}_{course_id}").set(data, merge=True)

    # ── Session Logs (Realtime DB) ─────────────────────────
    def log_event(self, user_id: str, event: dict):
        realtime_db.child(f"session_logs/{user_id}/{uuid.uuid4().hex}").set(event)

    def get_session_logs(self, user_id: str) -> dict:
        data = realtime_db.child(f"session_logs/{user_id}").get()
        return data or {}

    # ── Quiz Results ───────────────────────────────────────
    # Doc ID = "{user_id}_{module_id}" so we always have the latest score per (user, module)
    # without needing a composite Firestore index.
    def save_quiz_result(self, data: dict) -> str:
        doc_id = f"{data['user_id']}_{data['module_id']}"
        doc_ref = firestore_client.collection("quiz_results").document(doc_id)
        data["id"] = doc_id
        doc_ref.set(data)
        return doc_id

    def get_quiz_result_for_module(self, user_id: str, module_id: str) -> dict | None:
        doc_id = f"{user_id}_{module_id}"
        doc = firestore_client.collection("quiz_results").document(doc_id).get()
        return doc.to_dict() if doc.exists else None

    # ── Diagnostics ────────────────────────────────────────
    def save_diagnostic(self, user_id: str, data: dict):
        firestore_client.collection("diagnostics").document(user_id).set(data)

    def get_diagnostic(self, user_id: str) -> dict | None:
        doc = firestore_client.collection("diagnostics").document(user_id).get()
        return doc.to_dict() if doc.exists else None

    # ── Recommendations ────────────────────────────────────
    def save_recommendations(self, user_id: str, data: dict):
        firestore_client.collection("recommendations").document(user_id).set(data)

    def get_recommendations(self, user_id: str) -> dict | None:
        doc = firestore_client.collection("recommendations").document(user_id).get()
        return doc.to_dict() if doc.exists else None

    # ── Clustering snapshot ────────────────────────────────
    def save_clustering(self, data: dict):
        firestore_client.collection("clustering").document("latest").set(data)

    def get_clustering(self) -> dict | None:
        doc = firestore_client.collection("clustering").document("latest").get()
        return doc.to_dict() if doc.exists else None

    # ── All progress (admin/formateur) ─────────────────────
    def get_all_progress_all_users(self) -> list:
        docs = firestore_client.collection("progress").get()
        return [doc.to_dict() for doc in docs]

    # ── Certificates ───────────────────────────────────────
    # Doc ID = "{user_id}_{course_id}" → one certificate per (user, course)
    def save_certificate(self, user_id: str, course_id: str, data: dict) -> str:
        doc_id = f"{user_id}_{course_id}"
        data["id"] = doc_id
        firestore_client.collection("certificates").document(doc_id).set(data)
        return doc_id

    def get_certificate(self, user_id: str, course_id: str) -> dict | None:
        doc_id = f"{user_id}_{course_id}"
        doc = firestore_client.collection("certificates").document(doc_id).get()
        return doc.to_dict() if doc.exists else None

    def get_user_certificates(self, user_id: str) -> list:
        docs = (firestore_client.collection("certificates")
                .where("user_id", "==", user_id).get())
        return [doc.to_dict() for doc in docs]

    # ── Chat History ───────────────────────────────────────
    def save_chat_message(self, user_id: str, message: dict):
        (firestore_client.collection("chat_history")
         .document(user_id).collection("messages").add(message))

    def get_chat_history(self, user_id: str, limit: int = 10) -> list:
        docs = (firestore_client.collection("chat_history")
                .document(user_id).collection("messages")
                .order_by("timestamp", direction=fs.Query.DESCENDING)
                .limit(limit).get())
        return list(reversed([doc.to_dict() for doc in docs]))


firebase_service = FirebaseService()
