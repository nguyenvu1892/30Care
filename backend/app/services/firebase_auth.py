import firebase_admin
from firebase_admin import auth, credentials
from app.config import get_settings

settings = get_settings()

if not firebase_admin._apps:
    try:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
    except (FileNotFoundError, ValueError):
        firebase_admin.initialize_app()


async def verify_firebase_token(id_token: str) -> dict | None:
    try:
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception:
        return None
