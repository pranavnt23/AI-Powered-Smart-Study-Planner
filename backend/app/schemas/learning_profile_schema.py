from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class PreferredStudyTime(str, Enum):
    EARLY_MORNING = "early_morning"  # 05:00 - 08:00
    MORNING = "morning"              # 08:00 - 12:00
    AFTERNOON = "afternoon"          # 12:00 - 17:00
    EVENING = "evening"              # 17:00 - 21:00
    LATE_NIGHT = "late_night"        # 21:00 - 01:00


class LearningSpeed(str, Enum):
    SLOW = "slow"       # Thorough comprehension pace (1.35x time)
    MEDIUM = "medium"   # Balanced baseline pace (1.0x time)
    FAST = "fast"       # Rapid absorption pace (0.75x time)


class DifficultyPreference(str, Enum):
    GRADUAL = "gradual"         # Foundational prerequisites first
    BALANCED = "balanced"       # Mixed progression
    CHALLENGING = "challenging" # Target high-importance hard topics early


class RevisionFrequency(str, Enum):
    LOW = "low"         # Weekly summary review
    STANDARD = "standard" # Standard 1-3-7 spaced intervals
    HIGH = "high"       # Intensive active recall daily


class LearningProfileBase(BaseModel):
    available_hours_per_day: float = Field(
        default=4.0,
        ge=0.5,
        le=16.0,
        description="Available daily study hours (0.5 to 16.0 hours)"
    )
    preferred_study_time: PreferredStudyTime = Field(
        default=PreferredStudyTime.EVENING,
        description="Preferred time of day for high-focus sessions"
    )
    learning_speed: LearningSpeed = Field(
        default=LearningSpeed.MEDIUM,
        description="Student learning speed baseline"
    )
    difficulty_preference: DifficultyPreference = Field(
        default=DifficultyPreference.BALANCED,
        description="Pacing strategy for topic difficulty"
    )
    revision_frequency: RevisionFrequency = Field(
        default=RevisionFrequency.STANDARD,
        description="Cadence for spaced repetition reviews"
    )
    daily_focus_capacity: int = Field(
        default=240,
        ge=30,
        le=960,
        description="Maximum total daily focus limit in minutes"
    )
    session_duration_minutes: int = Field(
        default=45,
        ge=15,
        le=180,
        description="Target duration of a single study block in minutes"
    )
    break_duration_minutes: int = Field(
        default=15,
        ge=5,
        le=60,
        description="Rest duration between study blocks in minutes"
    )


class LearningProfileCreate(LearningProfileBase):
    pass


class LearningProfileUpdate(BaseModel):
    available_hours_per_day: Optional[float] = Field(None, ge=0.5, le=16.0)
    preferred_study_time: Optional[PreferredStudyTime] = None
    learning_speed: Optional[LearningSpeed] = None
    difficulty_preference: Optional[DifficultyPreference] = None
    revision_frequency: Optional[RevisionFrequency] = None
    daily_focus_capacity: Optional[int] = Field(None, ge=30, le=960)
    session_duration_minutes: Optional[int] = Field(None, ge=15, le=180)
    break_duration_minutes: Optional[int] = Field(None, ge=5, le=60)


class LearningProfileResponse(LearningProfileBase):
    id: int
    user_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SchedulerContextResponse(BaseModel):
    user_id: int
    daily_available_hours: float
    preferred_window: str
    speed_multiplier: float
    difficulty_bias: str
    revision_policy: str
    session_block_mins: int
    break_block_mins: int
    max_daily_focus_mins: int
