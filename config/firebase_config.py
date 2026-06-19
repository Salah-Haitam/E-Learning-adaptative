import firebase_admin
from firebase_admin import credentials, firestore, db
from core.config import settings


_initialized = False


def initialize_firebase():
    global _initialized
    if _initialized or firebase_admin._apps:
        _initialized = True
        return
    cred = credentials.Certificate({
        "type": "service_account",
        "project_id": settings.FIREBASE_PROJECT_ID,
        "private_key_id": settings.FIREBASE_PRIVATE_KEY_ID,
        "private_key": settings.FIREBASE_PRIVATE_KEY.replace("\\n", "\n"),
        "client_email": settings.FIREBASE_CLIENT_EMAIL,
        "client_id": settings.FIREBASE_CLIENT_ID,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    })
    firebase_admin.initialize_app(cred, {
        "databaseURL": f"https://{settings.FIREBASE_PROJECT_ID}-default-rtdb.firebaseio.com"
    })
    _initialized = True


class _LazyClient:
    """Defers Firebase init until first attribute access — keeps imports test-safe."""
    def __init__(self, factory):
        self._factory = factory
        self._real = None

    def _get(self):
        if self._real is None:
            initialize_firebase()
            self._real = self._factory()
        return self._real

    def __getattr__(self, name):
        return getattr(self._get(), name)

    def __call__(self, *args, **kwargs):
        return self._get()(*args, **kwargs)


firestore_client = _LazyClient(lambda: firestore.client())
realtime_db = _LazyClient(lambda: db.reference())
