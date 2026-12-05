
"""Password hashing, sign-in tokens, and the dependency that protects routes."""
import os
import re
import secrets
import time

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

import config  # noqa: F401  (loads .env if config.py calls load_dotenv)
from services import users

ALGORITHM = "HS256"
TOKEN_HOURS = 24

SECRET = os.getenv("JWT_SECRET")
if not SECRET:
    # Safe default for development: a random key. Everyone is signed out
    # whenever the server restarts. Set JWT_SECRET to keep sessions.
    SECRET = secrets.token_urlsafe(48)
    print(
        "WARNING: JWT_SECRET is not set. Using a temporary secret, "
        "so sign-ins reset when the server restarts."
    )

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
bearer = HTTPBearer(auto_error=False)


# ---------- input checks ----------

def normalize_email(email):
    return (email or "").strip().lower()


def validate_credentials(email, password, check_strength=True):
    if len(email) > 254 or not EMAIL_RE.match(email):
        raise HTTPException(status_code=422, detail="Enter a valid email address.")

    if check_strength:
        if len(password) < 8:
            raise HTTPException(
                status_code=422,
                detail="Password must be at least 8 characters.",
            )
        if len(password.encode("utf-8")) > 72:
            # bcrypt only uses the first 72 bytes, so refuse longer ones.
            raise HTTPException(
                status_code=422,
                detail="Password is too long (72 bytes maximum).",
            )


# ---------- passwords ----------

def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password, password_hash):
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"), password_hash.encode("utf-8")
        )
    except ValueError:
        return False


# Used to spend the same time on unknown emails as on wrong passwords.
DUMMY_HASH = hash_password("not-a-real-password")


# ---------- tokens ----------

def create_token(user_id, email):
    now = int(time.time())
    payload = {
        "sub": str(user_id),
        "email": email,
        "iat": now,
        "exp": now + TOKEN_HOURS * 3600,
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def _unauthorized(message):
    return HTTPException(
        status_code=401,
        detail=message,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> dict:
    """Use as a route dependency: user: dict = Depends(get_current_user)."""
    if credentials is None:
        raise _unauthorized("Please sign in.")

    try:
        payload = jwt.decode(
            credentials.credentials, SECRET, algorithms=[ALGORITHM]
        )
    except jwt.ExpiredSignatureError:
        raise _unauthorized("Your session expired. Please sign in again.")
    except jwt.PyJWTError:
        raise _unauthorized("Invalid sign-in token.")

    try:
        user = users.get_user_by_id(int(payload["sub"]))
    except (KeyError, ValueError, TypeError):
        user = None

    if user is None:
        raise _unauthorized("Account not found. Please sign in again.")

    return {"id": user["id"], "email": user["email"]}
