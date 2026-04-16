"""
Answer router for handling answer submission and scoring.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from models import User, AnswerRecord
from database import get_db

router = APIRouter()

# Path to questions data file
QUESTIONS_FILE = Path(__file__).parent.parent / "data" / "questions.json"

# Score mapping based on difficulty
SCORE_MAP = {
    "easy": 50,
    "medium": 100,
    "hard": 150
}


class AnswerRequest(BaseModel):
    """Request model for answer submission."""
    user_id: int
    question_id: str
    user_answer: str | List[str]  # Single answer for single/judge, list for multi
    combo_count: int = 0  # 连对计数，用于 combo 加分
    time_remaining: int = 0  # 限时模式剩余时间（秒）
    mode: str = ""  # 游戏模式：level, timed, random, pk


class AnswerResponse(BaseModel):
    """Response model for answer submission."""
    question_id: str
    user_answer: str | List[str]
    correct_answer: str | List[str]
    is_correct: bool
    score: int
    explanation: str
    total_score: int  # User's updated total score


def load_question(question_id: str) -> dict:
    """
    Load a specific question from the JSON file.
    """
    if not QUESTIONS_FILE.exists():
        raise HTTPException(status_code=500, detail="Questions data file not found")

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        questions = json.load(f)

    question = next((q for q in questions if q["id"] == question_id), None)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    return question


def check_answer(user_answer: str | List[str], correct_answer: str | List[str], question_type: str) -> bool:
    """
    Check if user's answer is correct.
    - For single/judge: compare string
    - For multi: compare lists (all must match)
    """
    if question_type == "multi":
        # Multi-choice: all answers must match
        if isinstance(user_answer, list) and isinstance(correct_answer, list):
            return set(user_answer) == set(correct_answer)
        return False
    else:
        # Single or judge: compare as string
        return str(user_answer).strip().upper() == str(correct_answer).strip().upper()


@router.post("", response_model=AnswerResponse)
def submit_answer(request: AnswerRequest, db: Session = Depends(get_db)):
    """
    Submit an answer for a question.
    Records the answer result and calculates score based on difficulty.
    Score: easy=50, medium=100, hard=150

    Combo bonus: 连对3题+50, 连对5题+100, 连对10题+200
    Timed mode: 基础分 × (1 + 剩余时间/60)
    """
    # Verify user exists
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Load question
    question = load_question(request.question_id)

    # Check answer
    is_correct = check_answer(
        request.user_answer,
        question["answer"],
        question["type"]
    )

    # Calculate base score based on difficulty
    difficulty = question["difficulty"]
    base_score = SCORE_MAP.get(difficulty, 50) if is_correct else 0

    # Calculate final score with bonuses
    final_score = base_score

    if is_correct and base_score > 0:
        # Combo bonus: 连对3题+50, 连对5题+100, 连对10题+200
        combo_bonus = 0
        combo_count = request.combo_count
        if combo_count >= 10:
            combo_bonus = 200
        elif combo_count >= 5:
            combo_bonus = 100
        elif combo_count >= 3:
            combo_bonus = 50

        # Timed mode bonus: 基础分 × (1 + 剩余时间/60)
        timed_bonus = 0
        if request.mode == "timed" and request.time_remaining > 0:
            timed_multiplier = 1 + (request.time_remaining / 60)
            timed_bonus = int(base_score * (timed_multiplier - 1))

        final_score = base_score + combo_bonus + timed_bonus

    # Update user stats
    if is_correct:
        user.correct_count += 1
        user.total_score += final_score
    else:
        user.wrong_count += 1

    # Create answer record
    answer_record = AnswerRecord(
        user_id=user.id,
        question_id=request.question_id,
        category=question["category"],
        difficulty=difficulty,
        is_correct=is_correct,
        score=final_score
    )
    db.add(answer_record)
    db.commit()

    return AnswerResponse(
        question_id=request.question_id,
        user_answer=request.user_answer,
        correct_answer=question["answer"],
        is_correct=is_correct,
        score=final_score,
        explanation=question["explanation"],
        total_score=user.total_score
    )


@router.get("/history/{user_id}")
def get_answer_history(user_id: int, limit: int = 20, db: Session = Depends(get_db)):
    """
    Get user's recent answer history.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    records = db.query(AnswerRecord).filter(
        AnswerRecord.user_id == user_id
    ).order_by(AnswerRecord.answered_at.desc()).limit(limit).all()

    return {
        "records": [
            {
                "question_id": r.question_id,
                "category": r.category,
                "difficulty": r.difficulty,
                "is_correct": r.is_correct,
                "score": r.score,
                "answered_at": r.answered_at
            }
            for r in records
        ],
        "total": len(records)
    }