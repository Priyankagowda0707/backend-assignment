from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.exceptions import AppError
from app.models import RoleEnum, User, UserStatusEnum
from app.schemas import UserCreate, UserUpdate


def create_user(session: Session, payload: UserCreate) -> User:
    existing_user = session.scalar(select(User).where(User.email == payload.email))
    if existing_user is not None:
        raise AppError(409, "USER_EXISTS", "A user with this email already exists.")

    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        status=payload.status,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def list_users(
    session: Session,
    *,
    role: RoleEnum | None = None,
    status: UserStatusEnum | None = None,
) -> list[User]:
    statement = select(User).order_by(User.created_at.asc())
    if role is not None:
        statement = statement.where(User.role == role)
    if status is not None:
        statement = statement.where(User.status == status)
    return list(session.scalars(statement).all())


def get_user_or_404(session: Session, user_id: int) -> User:
    user = session.get(User, user_id)
    if user is None:
        raise AppError(404, "USER_NOT_FOUND", "User was not found.")
    return user


def update_user(session: Session, *, actor: User, target_user: User, payload: UserUpdate) -> User:
    updates = payload.model_dump(exclude_unset=True)

    if actor.id == target_user.id:
        if updates.get("status") == UserStatusEnum.inactive:
            raise AppError(400, "INVALID_USER_UPDATE", "You cannot deactivate your own account.")
        if "role" in updates and updates["role"] != RoleEnum.admin:
            raise AppError(400, "INVALID_USER_UPDATE", "You cannot remove your own admin access.")

    if "email" in updates and updates["email"] != target_user.email:
        existing_user = session.scalar(
            select(User).where(User.email == updates["email"], User.id != target_user.id)
        )
        if existing_user is not None:
            raise AppError(409, "USER_EXISTS", "A user with this email already exists.")
        target_user.email = updates["email"]

    if "name" in updates:
        target_user.name = updates["name"]

    if "password" in updates:
        target_user.password_hash = hash_password(updates["password"])

    if "role" in updates:
        target_user.role = updates["role"]

    if "status" in updates:
        target_user.status = updates["status"]

    session.commit()
    session.refresh(target_user)
    return target_user
