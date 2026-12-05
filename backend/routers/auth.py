
import time
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from services import users
from services.security import (
    DUMMY_HASH,
    create_token,
    get_current_user,
    hash_password,
    normalize_email,
    validate_credentials,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

# Basic brute-force protection (kept in memory, so it resets on restart).
MAX_FAILURES = 8
WINDOW_SECONDS = 300
_failures = defaultdict(list)


class Credentials(BaseModel):
    email: str
    password: str


def _session(user_id, email):
    return {
        "token": create_token(user_id, email),
        "user": {"id": user_id, "email": email},
    }


def _recent_failures(email):
    cutoff = time.time() - WINDOW_SECONDS
    _failures[email] = [t for t in _failures[email] if t > cutoff]
    return len(_failures[email])


@router.post("/signup", status_code=201)
def signup(data: Credentials):
    email = normalize_email(data.email)
    validate_credentials(email, data.password)

    user_id = users.create_user(email, hash_password(data.password))
    if user_id is None:
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        )

    return _session(user_id, email)


@router.post("/login")
def login(data: Credentials):
    email = normalize_email(data.email)
    validate_credentials(email, data.password, check_strength=False)

    if _recent_failures(email) >= MAX_FAILURES:
        raise HTTPException(
            status_code=429,
            detail="Too many failed attempts. Try again in a few minutes.",
        )

    user = users.get_user_by_email(email)

    if user is None:
        verify_password(data.password, DUMMY_HASH)  # keep timing similar
        ok = False
    else:
        ok = verify_password(data.password, user["password_hash"])

    if not ok:
        _failures[email].append(time.time())
        # Same message for unknown email and wrong password.
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    _failures.pop(email, None)
    return _session(user["id"], user["email"])


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return {"user": user}
