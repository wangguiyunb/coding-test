"""
User router for handling user-related API endpoints.
"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from models import User
from database import get_db

router = APIRouter()


class LoginRequest(BaseModel):
    """Request model for user login."""
    nickname: str


class LoginResponse(BaseModel):
    """Response model for user login."""
    user_id: int
    nickname: str
    token: str
    created_at: datetime


class UserStatsResponse(BaseModel):
    """Response model for user statistics."""
    user_id: int
    nickname: str
    total_score: int
    correct_count: int
    wrong_count: int
    accuracy: float
    level: str
    level_index: int
    pk_win_count: int
    pk_lose_count: int
    created_at: datetime


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    Quick login with nickname.
    If user doesn't exist, create a new one.
    Returns user ID and a simple token (UUID).
    """
    # Check if user exists
    user = db.query(User).filter(User.nickname == request.nickname).first()

    if user:
        # Generate new token for existing user
        token = str(uuid.uuid4())
        return LoginResponse(
            user_id=user.id,
            nickname=user.nickname,
            token=token,
            created_at=user.created_at
        )

    # Create new user
    new_user = User(nickname=request.nickname)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = str(uuid.uuid4())
    return LoginResponse(
        user_id=new_user.id,
        nickname=new_user.nickname,
        token=token,
        created_at=new_user.created_at
    )


@router.get("/stats/{user_id}", response_model=UserStatsResponse)
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    """
    Get user statistics including total score, accuracy, and level/rank.
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserStatsResponse(
        user_id=user.id,
        nickname=user.nickname,
        total_score=user.total_score,
        correct_count=user.correct_count,
        wrong_count=user.wrong_count,
        accuracy=user.get_accuracy(),
        level=user.get_level(),
        level_index=user.get_level_index(),
        pk_win_count=user.pk_win_count,
        pk_lose_count=user.pk_lose_count,
        created_at=user.created_at
    )