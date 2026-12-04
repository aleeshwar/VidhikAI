import hashlib
import secrets
import sqlite3
import time

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, EmailStr, Field
from pwdlib import PasswordHash

from storage import database

router = APIRouter(prefix="/auth")
bearer = HTTPBearer(auto_error=False)
passwords = PasswordHash.recommended()
dummy_hash = passwords.hash(secrets.token_urlsafe())
SESSION_SECONDS = 7 * 24 * 3600


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def require_session(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials:
        key = token_hash(credentials.credentials)
        with database() as db:
            session = db.execute(
                "SELECT email, token_hash FROM sessions WHERE token_hash = ? AND expires_at > ?",
                (key, int(time.time())),
            ).fetchone()
        if session:
            return session
    raise HTTPException(401, "Please sign in again.", headers={"WWW-Authenticate": "Bearer"})


@router.post("/signup", status_code=201)
def signup(credentials: Credentials):
    if len(credentials.password) < 12:
        raise HTTPException(422, "Use at least 12 characters for your password.")
    email = credentials.email.lower()
    hashed = passwords.hash(credentials.password)
    try:
        with database() as db:
            db.execute("INSERT INTO users VALUES (?, ?)", (email, hashed))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "An account already exists for this email.") from None
    return {"email": email}


@router.post("/signin")
def signin(credentials: Credentials):
    email = credentials.email.lower()
    with database() as db:
        user = db.execute("SELECT password_hash FROM users WHERE email = ?", (email,)).fetchone()
        valid = passwords.verify(credentials.password, user["password_hash"] if user else dummy_hash)
        if not user or not valid:
            raise HTTPException(401, "Invalid email or password.")
        token = secrets.token_urlsafe(32)
        now = int(time.time())
        db.execute("DELETE FROM sessions WHERE expires_at <= ?", (now,))
        db.execute("INSERT INTO sessions VALUES (?, ?, ?)", (token_hash(token), email, now + SESSION_SECONDS))
    return {"email": email, "token": token}


@router.post("/logout", status_code=204)
def logout(session=Depends(require_session)):
    with database() as db:
        db.execute("DELETE FROM sessions WHERE token_hash = ?", (session["token_hash"],))
    return Response(status_code=204)
