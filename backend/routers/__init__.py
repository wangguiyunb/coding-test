"""
Routers package for the coding test backend API.
"""
from routers.user import router as user_router
from routers.question import router as question_router
from routers.answer import router as answer_router
from routers.leaderboard import router as leaderboard_router
from routers.pk import router as pk_router

__all__ = [
    "user_router",
    "question_router",
    "answer_router",
    "leaderboard_router",
    "pk_router"
]