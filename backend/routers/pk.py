"""
PK router for handling PK battle-related API endpoints and WebSocket.
"""
import random
import asyncio
import json
from datetime import datetime
from typing import List, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from pydantic import BaseModel
from models import User, PKSession
from database import get_db

router = APIRouter()

# In-memory storage for active rooms and WebSocket connections
# Format: {room_id: {"user1_id": int, "user2_id": Optional[int], "questions": list, "scores": dict, "status": str}}
rooms: Dict[str, dict] = {}

# WebSocket connections per room: {room_id: {user_id: WebSocket}}
connections: Dict[str, Dict[int, WebSocket]] = {}


class PKCreateRequest(BaseModel):
    """Request model for creating a PK room."""
    user_id: int


class PKCreateResponse(BaseModel):
    """Response model for creating a PK room."""
    room_id: str
    user_id: int
    status: str


class PKJoinRequest(BaseModel):
    """Request model for joining a PK room."""
    room_id: str
    user_id: int


class PKJoinResponse(BaseModel):
    """Response model for joining a PK room."""
    room_id: str
    user1_id: int
    user2_id: int
    status: str


class PKStartRequest(BaseModel):
    """Request model for starting a PK session (legacy REST)."""
    user_id: int
    opponent_id: int  # Optional: for friend PK, 0 for random matching


class PKStartResponse(BaseModel):
    """Response model for starting PK."""
    session_id: int
    user1_id: int
    user2_id: int
    status: str
    created_at: datetime


class PKFinishRequest(BaseModel):
    """Request model for finishing PK."""
    session_id: int
    user_id: int
    score: int  # User's score in this PK round


class PKFinishResponse(BaseModel):
    """Response model for finishing PK."""
    session_id: int
    winner_id: int  # NULL if draw
    score1: int
    score2: int
    status: str
    ended_at: datetime


class PKHistoryResponse(BaseModel):
    """Response model for PK history."""
    records: List[dict]
    total: int


def generate_room_id() -> str:
    """Generate a 6-character alphanumeric room ID."""
    chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # Exclude confusing chars like I, O, 0, 1
    return "".join(random.choice(chars) for _ in range(6))


def load_pk_questions(count: int = 10) -> List[dict]:
    """Load questions for PK battle."""
    import json
    from pathlib import Path
    questions_file = Path(__file__).parent.parent / "data" / "questions.json"

    if not questions_file.exists():
        return []

    with open(questions_file, "r", encoding="utf-8") as f:
        all_questions = json.load(f)

    # Select random questions with mixed difficulty
    selected = random.sample(all_questions, min(count, len(all_questions)))
    return selected


# ==================== NEW REST ENDPOINTS ====================

@router.post("/create", response_model=PKCreateResponse)
def create_room(request: PKCreateRequest, db: Session = Depends(get_db)):
    """
    Create a new PK room.
    Generates a 6-character room ID and stores room info in memory.
    """
    # Verify user exists
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Generate unique room ID
    room_id = generate_room_id()
    while room_id in rooms:
        room_id = generate_room_id()

    # Load PK questions
    questions = load_pk_questions(10)

    # Create room in memory
    rooms[room_id] = {
        "user1_id": request.user_id,
        "user2_id": None,
        "questions": questions,
        "current_index": 0,
        "scores": {str(request.user_id): 0},
        "answers": {},
        "status": "waiting",  # waiting -> ready -> ongoing -> finished
        "created_at": datetime.utcnow()
    }

    return PKCreateResponse(
        room_id=room_id,
        user_id=request.user_id,
        status="waiting"
    )


@router.post("/join", response_model=PKJoinResponse)
def join_room(request: PKJoinRequest, db: Session = Depends(get_db)):
    """
    Join an existing PK room.
    Adds player2 to the room and updates status to 'ready'.
    """
    # Verify user exists
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Check room exists
    room = rooms.get(request.room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    # Check room is in waiting state
    if room["status"] != "waiting":
        raise HTTPException(status_code=400, detail="Room is not available for joining")

    # Check user is not already in room
    if room["user1_id"] == request.user_id:
        raise HTTPException(status_code=400, detail="You are already the room creator")

    # Check room doesn't already have player2
    if room["user2_id"] is not None:
        raise HTTPException(status_code=400, detail="Room is already full")

    # Add player2 to room
    room["user2_id"] = request.user_id
    room["scores"][str(request.user_id)] = 0
    room["status"] = "ready"

    return PKJoinResponse(
        room_id=request.room_id,
        user1_id=room["user1_id"],
        user2_id=room["user2_id"],
        status="ready"
    )


@router.get("/room/{room_id}")
def get_room_info(room_id: str, db: Session = Depends(get_db)):
    """
    Get room information.
    """
    room = rooms.get(room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    user1 = db.query(User).filter(User.id == room["user1_id"]).first()
    user2 = db.query(User).filter(User.id == room["user2_id"]).first() if room["user2_id"] else None

    return {
        "room_id": room_id,
        "user1": {
            "id": user1.id if user1 else None,
            "nickname": user1.nickname if user1 else None,
            "score": room["scores"].get(str(room["user1_id"]), 0)
        },
        "user2": {
            "id": user2.id if user2 else None,
            "nickname": user2.nickname if user2 else None,
            "score": room["scores"].get(str(room["user2_id"]), 0) if room["user2_id"] else None
        },
        "status": room["status"],
        "current_index": room["current_index"],
        "total_questions": len(room["questions"])
    }


# ==================== LEGACY REST ENDPOINTS ====================

@router.post("/start", response_model=PKStartResponse)
def start_pk(request: PKStartRequest, db: Session = Depends(get_db)):
    """
    Start a PK session with an opponent (legacy REST endpoint).
    If opponent_id is 0, will match a random online user.
    """
    # Verify user1 exists
    user1 = db.query(User).filter(User.id == request.user_id).first()
    if not user1:
        raise HTTPException(status_code=404, detail="User 1 not found")

    # Determine opponent
    if request.opponent_id == 0:
        users = db.query(User).filter(User.id != request.user_id).all()
        if not users:
            raise HTTPException(status_code=404, detail="No available opponents for matching")
        user2 = random.choice(users)
    else:
        user2 = db.query(User).filter(User.id == request.opponent_id).first()
        if not user2:
            raise HTTPException(status_code=404, detail="Opponent not found")

    # Create PK session in database
    pk_session = PKSession(
        user1_id=user1.id,
        user2_id=user2.id,
        status="ongoing"
    )
    db.add(pk_session)
    db.commit()
    db.refresh(pk_session)

    return PKStartResponse(
        session_id=pk_session.id,
        user1_id=pk_session.user1_id,
        user2_id=pk_session.user2_id,
        status=pk_session.status,
        created_at=pk_session.created_at
    )


@router.post("/finish", response_model=PKFinishResponse)
def finish_pk(request: PKFinishRequest, db: Session = Depends(get_db)):
    """
    Finish a PK session by submitting final score (legacy REST endpoint).
    """
    pk_session = db.query(PKSession).filter(PKSession.id == request.session_id).first()
    if not pk_session:
        raise HTTPException(status_code=404, detail="PK session not found")

    if pk_session.status != "ongoing":
        raise HTTPException(status_code=400, detail="PK session already finished")

    if request.user_id not in [pk_session.user1_id, pk_session.user2_id]:
        raise HTTPException(status_code=403, detail="User not part of this PK session")

    # Update score
    if request.user_id == pk_session.user1_id:
        pk_session.score1 = request.score
    else:
        pk_session.score2 = request.score

    # Generate opponent score for demo (in real impl, both submit)
    if request.user_id == pk_session.user1_id:
        opponent_score = random.randint(50, 500)
        pk_session.score2 = opponent_score
    else:
        opponent_score = random.randint(50, 500)
        pk_session.score1 = opponent_score

    # Determine winner
    if pk_session.score1 > pk_session.score2:
        pk_session.winner_id = pk_session.user1_id
        winner = db.query(User).filter(User.id == pk_session.user1_id).first()
        loser = db.query(User).filter(User.id == pk_session.user2_id).first()
    elif pk_session.score2 > pk_session.score1:
        pk_session.winner_id = pk_session.user2_id
        winner = db.query(User).filter(User.id == pk_session.user2_id).first()
        loser = db.query(User).filter(User.id == pk_session.user1_id).first()
    else:
        pk_session.winner_id = None
        winner = None
        loser = None

    # Update user stats
    if winner:
        winner.pk_win_count += 1
    if loser:
        loser.pk_lose_count += 1

    pk_session.status = "finished"
    pk_session.ended_at = datetime.utcnow()
    db.commit()

    return PKFinishResponse(
        session_id=pk_session.id,
        winner_id=pk_session.winner_id,
        score1=pk_session.score1,
        score2=pk_session.score2,
        status=pk_session.status,
        ended_at=pk_session.ended_at
    )


@router.get("/history/{user_id}", response_model=PKHistoryResponse)
def get_pk_history(user_id: int, limit: int = 20, db: Session = Depends(get_db)):
    """Get user's PK battle history."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    sessions = db.query(PKSession).filter(
        (PKSession.user1_id == user_id) | (PKSession.user2_id == user_id)
    ).order_by(PKSession.created_at.desc()).limit(limit).all()

    records = []
    for s in sessions:
        is_user1 = s.user1_id == user_id
        opponent_id = s.user2_id if is_user1 else s.user1_id
        opponent = db.query(User).filter(User.id == opponent_id).first()

        user_score = s.score1 if is_user1 else s.score2
        opponent_score = s.score2 if is_user1 else s.score1

        if s.winner_id is None:
            result = "draw"
        elif s.winner_id == user_id:
            result = "win"
        else:
            result = "lose"

        records.append({
            "session_id": s.id,
            "opponent_id": opponent_id,
            "opponent_nickname": opponent.nickname if opponent else "Unknown",
            "user_score": user_score,
            "opponent_score": opponent_score,
            "result": result,
            "status": s.status,
            "created_at": s.created_at,
            "ended_at": s.ended_at
        })

    return PKHistoryResponse(records=records, total=len(records))


@router.get("/status/{session_id}")
def get_pk_status(session_id: int, db: Session = Depends(get_db)):
    """Get PK session status and scores."""
    pk_session = db.query(PKSession).filter(PKSession.id == session_id).first()
    if not pk_session:
        raise HTTPException(status_code=404, detail="PK session not found")

    user1 = db.query(User).filter(User.id == pk_session.user1_id).first()
    user2 = db.query(User).filter(User.id == pk_session.user2_id).first()

    return {
        "session_id": pk_session.id,
        "user1": {"id": user1.id, "nickname": user1.nickname, "score": pk_session.score1},
        "user2": {"id": user2.id, "nickname": user2.nickname, "score": pk_session.score2},
        "winner_id": pk_session.winner_id,
        "status": pk_session.status,
        "created_at": pk_session.created_at,
        "ended_at": pk_session.ended_at
    }


# ==================== WEBSOCKET HANDLER ====================

async def pk_websocket_handler(websocket: WebSocket, room_id: str):
    """
    WebSocket handler for real-time PK battles.
    Message protocol:
    - Client -> Server: {"type": "join|answer|heartbeat", ...}
    - Server -> Client: {"type": "waiting|start|score_update|question|finish", ...}
    """
    await websocket.accept()

    room = rooms.get(room_id)
    if not room:
        await websocket.send_json({"type": "error", "message": "Room not found"})
        await websocket.close()
        return

    user_id = None

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "join":
                user_id = data.get("user_id")
                if not user_id:
                    await websocket.send_json({"type": "error", "message": "Missing user_id"})
                    continue

                # Register connection
                if room_id not in connections:
                    connections[room_id] = {}
                connections[room_id][user_id] = websocket

                # Send waiting status
                await websocket.send_json({
                    "type": "waiting",
                    "room_id": room_id,
                    "status": room["status"]
                })

                # If both players connected, start the game
                if len(connections[room_id]) == 2 and room["status"] == "ready":
                    room["status"] = "ongoing"
                    await broadcast_to_room(room_id, {
                        "type": "start",
                        "questions": room["questions"],
                        "room_id": room_id
                    })
                    # Start first question timer
                    asyncio.create_task(question_timer(room_id))

            elif msg_type == "answer":
                if not user_id or room["status"] != "ongoing":
                    continue

                question_index = data.get("question_index")
                answer = data.get("answer")

                # Store answer
                room["answers"][f"{user_id}_{question_index}"] = answer

                # Check answer and update score
                if question_index < len(room["questions"]):
                    question = room["questions"][question_index]
                    correct = check_pk_answer(answer, question["answer"], question["type"])
                    if correct:
                        score = get_pk_score(question["difficulty"])
                        room["scores"][str(user_id)] = room["scores"].get(str(user_id), 0) + score

                # Broadcast score update
                await broadcast_to_room(room_id, {
                    "type": "score_update",
                    "scores": room["scores"],
                    "answered_user": user_id
                })

            elif msg_type == "heartbeat":
                await websocket.send_json({"type": "heartbeat_ack"})

    except WebSocketDisconnect:
        if user_id and room_id in connections:
            del connections[room_id][user_id]
            # Notify other player
            await broadcast_to_room(room_id, {
                "type": "player_disconnected",
                "user_id": user_id
            })


async def broadcast_to_room(room_id: str, message: dict):
    """Broadcast message to all connections in a room."""
    if room_id not in connections:
        return

    for user_id, ws in connections[room_id].items():
        try:
            await ws.send_json(message)
        except:
            pass


async def question_timer(room_id: str):
    """Timer for each PK question (15 seconds)."""
    room = rooms.get(room_id)
    if not room:
        return

    while room["status"] == "ongoing" and room["current_index"] < len(room["questions"]):
        # Send current question
        current_q = room["questions"][room["current_index"]]
        await broadcast_to_room(room_id, {
            "type": "question",
            "index": room["current_index"],
            "question": current_q,
            "time_remaining": 15
        })

        # Wait 15 seconds
        for remaining in range(15, 0, -1):
            await asyncio.sleep(1)
            await broadcast_to_room(room_id, {
                "type": "time_tick",
                "remaining": remaining - 1
            })

        # Move to next question
        room["current_index"] += 1

        # Check if game finished
        if room["current_index"] >= len(room["questions"]):
            room["status"] = "finished"

            # Determine winner
            score1 = room["scores"].get(str(room["user1_id"]), 0)
            score2 = room["scores"].get(str(room["user2_id"]), 0)

            if score1 > score2:
                winner_id = room["user1_id"]
            elif score2 > score1:
                winner_id = room["user2_id"]
            else:
                winner_id = None

            await broadcast_to_room(room_id, {
                "type": "finish",
                "winner_id": winner_id,
                "scores": room["scores"]
            })

            # Save to database
            await save_pk_session(room_id, room)
            break


def check_pk_answer(user_answer: str | list, correct_answer: str | list, question_type: str) -> bool:
    """Check if PK answer is correct."""
    if question_type == "multi":
        if isinstance(user_answer, list) and isinstance(correct_answer, list):
            return set(user_answer) == set(correct_answer)
        return False
    else:
        return str(user_answer).strip().upper() == str(correct_answer).strip().upper()


def get_pk_score(difficulty: str) -> int:
    """Get score based on difficulty for PK."""
    return {"easy": 50, "medium": 100, "hard": 150}.get(difficulty, 50)


async def save_pk_session(room_id: str, room: dict):
    """Save PK session to database after game ends."""
    from database import SessionLocal

    db = SessionLocal()
    try:
        # Create PK session record
        pk_session = PKSession(
            user1_id=room["user1_id"],
            user2_id=room["user2_id"],
            score1=room["scores"].get(str(room["user1_id"]), 0),
            score2=room["scores"].get(str(room["user2_id"]), 0),
            winner_id=room["user1_id"] if room["scores"].get(str(room["user1_id"]), 0) > room["scores"].get(str(room["user2_id"]), 0)
                      else room["user2_id"] if room["scores"].get(str(room["user2_id"]), 0) > room["scores"].get(str(room["user1_id"]), 0)
                      else None,
            status="finished",
            ended_at=datetime.utcnow()
        )
        db.add(pk_session)

        # Update user stats
        if pk_session.winner_id == room["user1_id"]:
            user1 = db.query(User).filter(User.id == room["user1_id"]).first()
            user2 = db.query(User).filter(User.id == room["user2_id"]).first()
            if user1:
                user1.pk_win_count += 1
            if user2:
                user2.pk_lose_count += 1
        elif pk_session.winner_id == room["user2_id"]:
            user1 = db.query(User).filter(User.id == room["user1_id"]).first()
            user2 = db.query(User).filter(User.id == room["user2_id"]).first()
            if user1:
                user1.pk_lose_count += 1
            if user2:
                user2.pk_win_count += 1

        db.commit()

        # Clean up room
        if room_id in rooms:
            del rooms[room_id]
        if room_id in connections:
            del connections[room_id]
    finally:
        db.close()