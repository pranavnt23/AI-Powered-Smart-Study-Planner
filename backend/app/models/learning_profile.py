from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    TIMESTAMP,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class LearningProfile(Base):
    """
    Dedicated 1-to-1 Learning Profile for each student.
    Stores explicit study constraints and learning characteristics used by
    the AI Study Scheduler, Spaced Revision Planner, and AI Mentor.
    """
    __tablename__ = "learning_profiles"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )

    # Core scheduling constraints
    available_hours_per_day = Column(Float, nullable=False, default=4.0)
    preferred_study_time = Column(String(30), nullable=False, default="evening")
    learning_speed = Column(String(20), nullable=False, default="medium")
    difficulty_preference = Column(String(20), nullable=False, default="balanced")
    revision_frequency = Column(String(20), nullable=False, default="standard")

    # Focus and cognitive load session sizing
    daily_focus_capacity = Column(Integer, nullable=False, default=240)  # Total focus capacity (minutes)
    session_duration_minutes = Column(Integer, nullable=False, default=45) # Single study block (minutes)
    break_duration_minutes = Column(Integer, nullable=False, default=15)   # Short break (minutes)

    created_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now()
    )
    updated_at = Column(
        TIMESTAMP(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    user = relationship("User", back_populates="learning_profile")
