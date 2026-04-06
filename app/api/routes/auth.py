from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_token, get_current_user, get_db
from app.models import User
from app.schemas import LoginRequest, LoginResponse, MessageResponse, UserResponse
from app.services.auth import login_user, revoke_token


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> LoginResponse:
    token, user = login_user(db, payload)
    return LoginResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/logout", response_model=MessageResponse, status_code=status.HTTP_200_OK)
def logout(
    token: str = Depends(get_current_token),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    revoke_token(db, token)
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse.model_validate(current_user)
