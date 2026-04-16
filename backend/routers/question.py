"""
Question router for handling question-related API endpoints.
"""
import json
import random
from pathlib import Path
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

router = APIRouter()

# Path to questions data file
QUESTIONS_FILE = Path(__file__).parent.parent / "data" / "questions.json"


class Question(BaseModel):
    """Question model for API response."""
    id: str
    category: str
    type: str  # single, judge, multi
    difficulty: str  # easy, medium, hard
    content: str
    options: List[str]
    answer: str | List[str]
    explanation: str


class QuestionResponse(BaseModel):
    """Response model for questions endpoint."""
    questions: List[Question]
    total: int


def load_questions() -> List[dict]:
    """
    Load questions from JSON file.
    """
    if not QUESTIONS_FILE.exists():
        raise HTTPException(status_code=500, detail="Questions data file not found")

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@router.get("", response_model=QuestionResponse)
def get_questions(
    mode: Optional[str] = Query(None, description="Game mode: practice, challenge, pk"),
    category: Optional[str] = Query(None, description="Question category: algo, network, os, database, frontend, backend, language"),
    difficulty: Optional[str] = Query(None, description="Difficulty level: easy, medium, hard"),
    count: Optional[int] = Query(10, ge=1, le=50, description="Number of questions to return")
):
    """
    Get filtered questions from the question bank.
    Supports filtering by mode, category, difficulty.
    Returns random selection of questions based on count parameter.
    """
    questions = load_questions()

    # Filter by category
    if category:
        questions = [q for q in questions if q["category"] == category]

    # Filter by difficulty
    if difficulty:
        questions = [q for q in questions if q["difficulty"] == difficulty]

    # Mode-specific filtering
    if mode == "practice":
        # Practice mode: mostly easy and medium questions
        easy_questions = [q for q in questions if q["difficulty"] == "easy"]
        medium_questions = [q for q in questions if q["difficulty"] == "medium"]
        selected = easy_questions[:count//2] + medium_questions[:count//2]
        if len(selected) < count:
            remaining = [q for q in questions if q["difficulty"] == "hard"]
            selected.extend(remaining[:count - len(selected)])
        questions = selected
    elif mode == "challenge":
        # Challenge mode: balanced mix of all difficulties
        easy = [q for q in questions if q["difficulty"] == "easy"]
        medium = [q for q in questions if q["difficulty"] == "medium"]
        hard = [q for q in questions if q["difficulty"] == "hard"]
        per_difficulty = count // 3
        selected = easy[:per_difficulty] + medium[:per_difficulty] + hard[:per_difficulty]
        if len(selected) < count:
            remaining = easy[per_difficulty:] + medium[per_difficulty:] + hard[per_difficulty:]
            selected.extend(remaining[:count - len(selected)])
        questions = selected
    elif mode == "pk":
        # PK mode: mostly medium and hard questions
        medium = [q for q in questions if q["difficulty"] == "medium"]
        hard = [q for q in questions if q["difficulty"] == "hard"]
        per_difficulty = count // 2
        selected = medium[:per_difficulty] + hard[:per_difficulty]
        if len(selected) < count:
            easy = [q for q in questions if q["difficulty"] == "easy"]
            selected.extend(easy[:count - len(selected)])
        questions = selected

    # Random selection if still too many
    if len(questions) > count:
        questions = random.sample(questions, count)

    return QuestionResponse(
        questions=[Question(**q) for q in questions],
        total=len(questions)
    )


@router.get("/{question_id}", response_model=Question)
def get_question_by_id(question_id: str):
    """
    Get a specific question by ID.
    """
    questions = load_questions()
    question = next((q for q in questions if q["id"] == question_id), None)

    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    return Question(**question)