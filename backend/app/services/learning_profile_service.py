import logging
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session

from app.models.learning_profile import LearningProfile
from app.schemas.learning_profile_schema import (
    LearningProfileCreate,
    LearningProfileUpdate,
    LearningSpeed,
)

logger = logging.getLogger(__name__)


class LearningProfileService:
    """
    Core business logic for managing student personalized learning profiles.
    Maintains study constraints and generates calibration parameters for future AI scheduling.
    """

    # Speed to time-dilation multiplier mapping for study session scheduling
    SPEED_MULTIPLIERS = {
        LearningSpeed.SLOW.value: 1.35,     # 35% more time per topic
        LearningSpeed.MEDIUM.value: 1.0,    # baseline 1:1 syllabus estimate
        LearningSpeed.FAST.value: 0.75,     # 25% faster pacing
    }

    @classmethod
    def get_profile_by_user_id(cls, db: Session, user_id: int) -> Optional[LearningProfile]:
        """Fetch the learning profile for a specific user ID."""
        return db.query(LearningProfile).filter(LearningProfile.user_id == user_id).first()

    @classmethod
    def get_or_create_default_profile(cls, db: Session, user_id: int) -> LearningProfile:
        """
        Retrieves the user's profile, or automatically provisions sensible defaults
        if they have not configured their study constraints yet.
        """
        profile = cls.get_profile_by_user_id(db, user_id)
        if not profile:
            logger.info(f"Creating default learning profile for user ID: {user_id}")
            profile = LearningProfile(
                user_id=user_id,
                available_hours_per_day=4.0,
                preferred_study_time="evening",
                learning_speed="medium",
                difficulty_preference="balanced",
                revision_frequency="standard",
                daily_focus_capacity=240,
                session_duration_minutes=45,
                break_duration_minutes=15,
            )
            db.add(profile)
            db.commit()
            db.refresh(profile)

        return profile

    @classmethod
    def create_profile(
        cls,
        db: Session,
        user_id: int,
        profile_in: LearningProfileCreate
    ) -> LearningProfile:
        """Explicitly creates a learning profile for the user."""
        existing = cls.get_profile_by_user_id(db, user_id)
        if existing:
            # If already exists, treat as update to prevent 1-to-1 violation
            update_data = LearningProfileUpdate(**profile_in.model_dump())
            return cls.update_profile(db, user_id, update_data)

        profile = LearningProfile(
            user_id=user_id,
            available_hours_per_day=profile_in.available_hours_per_day,
            preferred_study_time=profile_in.preferred_study_time.value,
            learning_speed=profile_in.learning_speed.value,
            difficulty_preference=profile_in.difficulty_preference.value,
            revision_frequency=profile_in.revision_frequency.value,
            daily_focus_capacity=profile_in.daily_focus_capacity,
            session_duration_minutes=profile_in.session_duration_minutes,
            break_duration_minutes=profile_in.break_duration_minutes,
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
        logger.info(f"Created custom learning profile for user ID: {user_id}")
        return profile

    @classmethod
    def update_profile(
        cls,
        db: Session,
        user_id: int,
        profile_update: LearningProfileUpdate
    ) -> LearningProfile:
        """Updates study constraints for the authenticated user."""
        profile = cls.get_or_create_default_profile(db, user_id)

        update_fields = profile_update.model_dump(exclude_unset=True)
        for field_name, value in update_fields.items():
            if value is not None:
                # Handle Enum string extraction
                enum_value = value.value if hasattr(value, "value") else value
                setattr(profile, field_name, enum_value)

        db.commit()
        db.refresh(profile)
        logger.info(f"Updated learning profile for user ID: {user_id}")
        return profile

    @classmethod
    def get_scheduler_context(cls, db: Session, user_id: int) -> Dict[str, Any]:
        """
        Prepares a normalized mathematical context dictionary
        consumed directly by the Stage 15 AI Study Scheduler.
        """
        profile = cls.get_or_create_default_profile(db, user_id)
        speed_mult = cls.SPEED_MULTIPLIERS.get(profile.learning_speed, 1.0)

        return {
            "user_id": profile.user_id,
            "daily_available_hours": profile.available_hours_per_day,
            "preferred_window": profile.preferred_study_time,
            "speed_multiplier": speed_mult,
            "difficulty_bias": profile.difficulty_preference,
            "revision_policy": profile.revision_frequency,
            "session_block_mins": profile.session_duration_minutes,
            "break_block_mins": profile.break_duration_minutes,
            "max_daily_focus_mins": profile.daily_focus_capacity,
        }
