from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import generate_access_token, verify_password
from app.exceptions import AppError
from app.models import AuthToken, User, UserStatusEnum, utcnow
from app.schemas import LoginRequest


def login_user(session: Session, payload: LoginRequest) -> tuple[str, User]:
    user = session.scalar(select(User).where(User.email == payload.email))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise AppError(401, "INVALID_CREDENTIALS", "Email or password is incorrect.")
    if user.status != UserStatusEnum.active:
        raise AppError(403, "USER_INACTIVE", "This user account is inactive.")

    token_value = generate_access_token()
    token = AuthToken(token=token_value, user_id=user.id)
    session.add(token)
    session.commit()
    session.refresh(user)
    return token_value, user


def get_user_from_token(session: Session, token_value: str) -> User:
    statement = (
        select(User)
        .join(AuthToken, AuthToken.user_id == User.id)
        .where(AuthToken.token == token_value, AuthToken.revoked_at.is_(None))
    )
    user = session.scalar(statement)
    if user is None:
        raise AppError(401, "INVALID_TOKEN", "Authentication token is invalid or expired.")
    if user.status != UserStatusEnum.active:
        raise AppError(403, "USER_INACTIVE", "This user account is inactive.")
    return user


def revoke_token(session: Session, token_value: str) -> None:
    token = session.scalar(
        select(AuthToken).where(AuthToken.token == token_value, AuthToken.revoked_at.is_(None))
    )
    if token is None:
        raise AppError(401, "INVALID_TOKEN", "Authentication token is invalid or expired.")

    token.revoked_at = utcnow()
    session.commit()
