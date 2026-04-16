"""
SQLAlchemy data models for the coding test backend.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    """
    User model for storing player information.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nickname = Column(String(50), unique=True, nullable=False)
    total_score = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    wrong_count = Column(Integer, default=0)
    pk_win_count = Column(Integer, default=0)
    pk_lose_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    answer_records = relationship("AnswerRecord", back_populates="user")
    pk_sessions_as_user1 = relationship("PKSession", foreign_keys="PKSession.user1_id", back_populates="user1")
    pk_sessions_as_user2 = relationship("PKSession", foreign_keys="PKSession.user2_id", back_populates="user2")

    # 闯关进度字段：记录每个分类的星级进度（用于闯关榜排序）
    # 存储为 JSON 格式：{"algo": 3, "network": 2, ...} 表示每个分类的星级
    level_progress = Column(String(100), default="{}")

    def get_level(self) -> str:
        """
        Calculate user level/rank based on total score.
        Level system according to Spec Section 8:
        实习生(0) → 初级工程师(500) → 中级工程师(2000) → 高级工程师(5000) →
        资深工程师(10000) → 技术专家(20000) → 架构师(40000) → CTO(80000)
        """
        score = self.total_score
        if score < 500:
            return "实习生"
        elif score < 2000:
            return "初级工程师"
        elif score < 5000:
            return "中级工程师"
        elif score < 10000:
            return "高级工程师"
        elif score < 20000:
            return "资深工程师"
        elif score < 40000:
            return "技术专家"
        elif score < 80000:
            return "架构师"
        else:
            return "CTO"

    def get_level_index(self) -> int:
        """
        Get numeric level index for ranking (0-7).
        According to Spec Section 8 thresholds.
        """
        score = self.total_score
        if score < 500:
            return 0
        elif score < 2000:
            return 1
        elif score < 5000:
            return 2
        elif score < 10000:
            return 3
        elif score < 20000:
            return 4
        elif score < 40000:
            return 5
        elif score < 80000:
            return 6
        else:
            return 7

    def get_accuracy(self) -> float:
        """
        Calculate answer accuracy rate.
        """
        total = self.correct_count + self.wrong_count
        if total == 0:
            return 0.0
        return round(self.correct_count / total * 100, 2)


class AnswerRecord(Base):
    """
    Answer record model for storing individual answer attempts.
    """
    __tablename__ = "answer_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question_id = Column(String(50), nullable=False)
    category = Column(String(20), nullable=False)
    difficulty = Column(String(10), nullable=False)  # easy, medium, hard
    is_correct = Column(Boolean, nullable=False)
    score = Column(Integer, nullable=False)  # Points earned (50/100/150 based on difficulty)
    answered_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="answer_records")


class PKSession(Base):
    """
    PK (battle) session model for storing PK match information.
    """
    __tablename__ = "pk_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user1_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user2_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    winner_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # NULL if draw
    score1 = Column(Integer, default=0)  # User1's score in this PK
    score2 = Column(Integer, default=0)  # User2's score in this PK
    status = Column(String(20), default="pending")  # pending, ongoing, finished
    created_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)

    # Relationships
    user1 = relationship("User", foreign_keys=[user1_id], back_populates="pk_sessions_as_user1")
    user2 = relationship("User", foreign_keys=[user2_id], back_populates="pk_sessions_as_user2")
    winner = relationship("User", foreign_keys=[winner_id])