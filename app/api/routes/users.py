from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models import RoleEnum, User, UserStatusEnum
from app.schemas import UserCreate, UserResponse, UserUpdate
from app.services.users import create_user, get_user_or_404, list_users, update_user


router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(
    payload: UserCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.admin)),
) -> UserResponse:
    user = create_user(db, payload)
    return UserResponse.model_validate(user)


@router.get("", response_model=list[UserResponse], status_code=status.HTTP_200_OK)
def list_users_endpoint(
    role: RoleEnum | None = Query(default=None),
    status_filter: UserStatusEnum | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.admin)),
) -> list[UserResponse]:
    users = list_users(db, role=role, status=status_filter)
    return [UserResponse.model_validate(user) for user in users]


@router.get("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
def get_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(RoleEnum.admin)),
) -> UserResponse:
    user = get_user_or_404(db, user_id)
    return UserResponse.model_validate(user)


@router.patch("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
def update_user_endpoint(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_roles(RoleEnum.admin)),
) -> UserResponse:
    user = get_user_or_404(db, user_id)
    updated_user = update_user(db, actor=current_admin, target_user=user, payload=payload)
    return UserResponse.model_validate(updated_user)
