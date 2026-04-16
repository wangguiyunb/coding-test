"""
Leaderboard router for handling ranking-related API endpoints.
"""
from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from models import User
from database import get_db

router = APIRouter()


class LeaderboardEntry(BaseModel):
    """Model for a single leaderboard entry."""
    rank: int
    user_id: int
    nickname: str
    score: int  # Total score or PK win count depending on type
    level: str
    level_index: int
    accuracy: float


class LeaderboardResponse(BaseModel):
    """Response model for leaderboard endpoint."""
    leaderboard: List[LeaderboardEntry]
    total: int


@router.get("", response_model=LeaderboardResponse)
def get_leaderboard(
    type: str = Query("total", description="Leaderboard type: total, level, pk"),
    limit: int = Query(20, ge=1, le=100, description="Number of entries to return"),
    db: Session = Depends(get_db)
):
    """
    Get leaderboard rankings.
    - type=total: ranked by total score
    - type=level: ranked by level (score) with additional info
    - type=pk: ranked by PK win count
    """
    if type == "total":
        # Total score leaderboard
        users = db.query(User).order_by(desc(User.total_score)).limit(limit).all()
        leaderboard = [
            LeaderboardEntry(
                rank=i + 1,
                user_id=u.id,
                nickname=u.nickname,
                score=u.total_score,
                level=u.get_level(),
                level_index=u.get_level_index(),
                accuracy=u.get_accuracy()
            )
            for i, u in enumerate(users)
        ]

    elif type == "level":
        # 闯关榜: ranked by total stars from level_progress + total_score
        # level_progress is JSON string like {"algo": 3, "network": 2, ...}
        # We need to calculate total stars and sort by that first
        import json

        users = db.query(User).order_by(
            desc(User.total_score),
            desc(User.correct_count)
        ).limit(limit).all()

        # Calculate total stars for each user
        def get_total_stars(level_progress_str):
            try:
                progress = json.loads(level_progress_str) if level_progress_str else {}
                return sum(progress.values())
            except:
                return 0

        # Sort by total stars first, then by total_score
        users_with_stars = [(u, get_total_stars(u.level_progress)) for u in users]
        users_with_stars.sort(key=lambda x: (x[1], x[0].total_score), reverse=True)

        leaderboard = [
            LeaderboardEntry(
                rank=i + 1,
                user_id=u.id,
                nickname=u.nickname,
                score=stars,  # Score represents total stars in level mode
                level=u.get_level(),
                level_index=u.get_level_index(),
                accuracy=u.get_accuracy()
            )
            for i, (u, stars) in enumerate(users_with_stars)
        ]

    elif type == "pk":
        # PK win count leaderboard
        users = db.query(User).order_by(
            desc(User.pk_win_count),
            desc(User.total_score)
        ).limit(limit).all()
        leaderboard = [
            LeaderboardEntry(
                rank=i + 1,
                user_id=u.id,
                nickname=u.nickname,
                score=u.pk_win_count,
                level=u.get_level(),
                level_index=u.get_level_index(),
                accuracy=u.get_accuracy()
            )
            for i, u in enumerate(users)
        ]

    else:
        # Default to total score leaderboard
        users = db.query(User).order_by(desc(User.total_score)).limit(limit).all()
        leaderboard = [
            LeaderboardEntry(
                rank=i + 1,
                user_id=u.id,
                nickname=u.nickname,
                score=u.total_score,
                level=u.get_level(),
                level_index=u.get_level_index(),
                accuracy=u.get_accuracy()
            )
            for i, u in enumerate(users)
        ]

    return LeaderboardResponse(
        leaderboard=leaderboard,
        total=len(leaderboard)
    )


@router.get("/user/{user_id}")
def get_user_rank(user_id: int, type: str = Query("total"), db: Session = Depends(get_db)):
    """
    Get a specific user's rank in the leaderboard.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if type == "total":
        # Calculate rank by total score
        users_with_higher_score = db.query(User).filter(
            User.total_score > user.total_score
        ).count()
        rank = users_with_higher_score + 1
        score = user.total_score

    elif type == "pk":
        # Calculate rank by PK wins
        users_with_more_wins = db.query(User).filter(
            User.pk_win_count > user.pk_win_count
        ).count()
        rank = users_with_more_wins + 1
        score = user.pk_win_count

    else:
        # Default to total score
        users_with_higher_score = db.query(User).filter(
            User.total_score > user.total_score
        ).count()
        rank = users_with_higher_score + 1
        score = user.total_score

    return {
        "user_id": user.id,
        "nickname": user.nickname,
        "rank": rank,
        "score": score,
        "level": user.get_level(),
        "level_index": user.get_level_index(),
        "accuracy": user.get_accuracy(),
        "type": type
    }