"""
VigiRail — Authentication API.

POST /api/auth/login  — OAuth2 password flow, rate-limited
GET  /api/auth/me     — identity of the calling token
"""

from __future__ import annotations

import json
import logging
from urllib.parse import urlencode
from urllib.request import urlopen

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from app.core.config import settings
from app.core.deps import AuthUser, get_current_user
from app.core.security import create_access_token, rate_limiter, verify_password
from app.core.users import ROLE_INSPECTOR, USERS, UserRecord, get_user
from app.models.schemas import LoginResponse, UserOut

logger = logging.getLogger("vigirail.auth")

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
) -> LoginResponse:
    """Authenticate with username + password and receive a JWT bearer token."""
    username = form_data.username.strip().lower()
    client_ip = request.client.host if request.client else "unknown"
    rate_key = f"{client_ip}:{username}"

    if not rate_limiter.allow(
        rate_key,
        limit=settings.login_rate_limit,
        window_seconds=settings.login_rate_window,
    ):
        logger.warning("Rate limit hit for %s", rate_key)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts. Try again in a minute.",
            headers={"Retry-After": str(settings.login_rate_window)},
        )

    record = get_user(username)
    # Same generic message for unknown user vs wrong password (no enumeration).
    if record is None or not verify_password(form_data.password, record.password_hash):
        logger.info("Failed login for '%s' from %s", username, client_ip)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    return _session(record, client_ip)


def _session(record: UserRecord, client_ip: str) -> LoginResponse:
    token = create_access_token(
        subject=record.username,
        role=record.role,
        secret_key=settings.secret_key,
        expires_minutes=settings.access_token_expire_minutes,
    )
    logger.info("Login OK: %s (%s) from %s", record.username, record.role, client_ip)
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        username=record.username,
        role=record.role,
        full_name=record.full_name,
        expires_in_minutes=settings.access_token_expire_minutes,
    )


@router.get("/me", response_model=UserOut)
def me(user: AuthUser = Depends(get_current_user)) -> UserOut:
    """Return the identity and role attached to the current token."""
    return UserOut(username=user.username, role=user.role, full_name=user.full_name)


@router.get("/config")
def auth_config() -> dict:
    return {"google_client_id": settings.google_client_id}


class GoogleLogin(BaseModel):
    credential: str


@router.post("/google", response_model=LoginResponse)
def google_login(body: GoogleLogin, request: Request) -> LoginResponse:
    """Verify a Google ID token. New Google users get the view-only Inspector role."""
    ip = request.client.host if request.client else "unknown"
    if not settings.google_client_id:
        raise HTTPException(503, "Google sign-in is not configured")
    if not rate_limiter.allow(f"{ip}:google", limit=settings.login_rate_limit, window_seconds=settings.login_rate_window):
        raise HTTPException(429, "Too many login attempts. Try again in a minute.")
    url = "https://oauth2.googleapis.com/tokeninfo?" + urlencode({"id_token": body.credential})
    try:
        with urlopen(url, timeout=10) as res:  # noqa: S310 - fixed https host
            info = json.load(res)
    except (OSError, ValueError) as exc:
        raise HTTPException(401, "Google sign-in failed") from exc
    if info.get("aud") != settings.google_client_id or str(info.get("email_verified")) != "true":
        raise HTTPException(401, "Google sign-in failed")
    email = info["email"].lower()
    record = USERS.get(email) or UserRecord(email, "!", ROLE_INSPECTOR, info.get("name") or email)
    USERS[email] = record
    return _session(record, ip)
