from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.schemas.learning_profile_schema import (
    LearningProfileCreate,
    LearningProfileUpdate,
    LearningProfileResponse,
    SchedulerContextResponse,
)
from app.services.learning_profile_service import LearningProfileService

router = APIRouter(
    prefix="/learning-profile",
    tags=["Learning Profile"]
)


@router.get("/me", response_model=LearningProfileResponse)
def get_my_learning_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve the personalized learning profile for the authenticated student.
    Provisions a default profile if one does not exist yet.
    """
    profile = LearningProfileService.get_or_create_default_profile(db, current_user.id)
    return profile


@router.put("/me", response_model=LearningProfileResponse)
def update_my_learning_profile(
    profile_update: LearningProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update study constraints and learning preferences for the authenticated student.
    """
    updated_profile = LearningProfileService.update_profile(db, current_user.id, profile_update)
    return updated_profile


@router.post("/me", response_model=LearningProfileResponse, status_code=status.HTTP_201_CREATED)
def create_or_replace_learning_profile(
    profile_in: LearningProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Explicitly set or reset the personalized learning profile for the authenticated student.
    """
    created_profile = LearningProfileService.create_profile(db, current_user.id, profile_in)
    return created_profile


@router.get("/scheduler-context", response_model=SchedulerContextResponse)
def get_scheduler_context(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Returns normalized mathematical parameters for the Stage 15 AI Study Scheduler.
    Derived strictly from the authenticated student's profile.
    """
    context = LearningProfileService.get_scheduler_context(db, current_user.id)
    return context
