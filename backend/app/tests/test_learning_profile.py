import unittest
from unittest.mock import MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi import HTTPException

from app.core.database import Base
from app.core.security import create_access_token, hash_password
from app.models.user import User
from app.models.session import UserSession
from app.models.learning_profile import LearningProfile
from app.schemas.learning_profile_schema import (
    LearningProfileCreate,
    LearningProfileUpdate,
    PreferredStudyTime,
    LearningSpeed,
    DifficultyPreference,
    RevisionFrequency,
)
from app.services.learning_profile_service import LearningProfileService
from app.api.deps import get_current_user
from app.api.routes.learning_profile import (
    get_my_learning_profile,
    update_my_learning_profile,
    create_or_replace_learning_profile,
    get_scheduler_context as api_get_scheduler_context,
)


class TestLearningProfileServiceAndAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False}
        )
        Base.metadata.create_all(cls.engine)
        cls.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=cls.engine)

    def setUp(self):
        self.db = self.SessionLocal()
        # Seed test users
        self.user_a = User(
            id=101,
            username="student_alice",
            email="alice@example.com",
            password_hash=hash_password("securepassword123"),
            is_active=True
        )
        self.user_b = User(
            id=102,
            username="student_bob",
            email="bob@example.com",
            password_hash=hash_password("securepassword456"),
            is_active=True
        )
        self.user_inactive = User(
            id=103,
            username="student_disabled",
            email="disabled@example.com",
            password_hash=hash_password("password789"),
            is_active=False
        )
        self.db.add_all([self.user_a, self.user_b, self.user_inactive])
        self.db.commit()

        # Generate tokens
        self.token_a = create_access_token({"sub": "101", "email": "alice@example.com"})
        self.token_b = create_access_token({"sub": "102", "email": "bob@example.com"})
        self.token_inactive = create_access_token({"sub": "103", "email": "disabled@example.com"})

    def tearDown(self):
        self.db.query(LearningProfile).delete()
        self.db.query(User).delete()
        self.db.commit()
        self.db.close()

    # ==================== SERVICE TESTS ====================

    def test_get_or_create_default_profile(self):
        """Verifies automatic default profile provisioning on first access."""
        profile = LearningProfileService.get_or_create_default_profile(self.db, self.user_a.id)

        self.assertIsNotNone(profile)
        self.assertEqual(profile.user_id, self.user_a.id)
        self.assertEqual(profile.available_hours_per_day, 4.0)
        self.assertEqual(profile.preferred_study_time, "evening")
        self.assertEqual(profile.learning_speed, "medium")
        self.assertEqual(profile.difficulty_preference, "balanced")
        self.assertEqual(profile.revision_frequency, "standard")

    def test_update_learning_profile(self):
        """Verifies updating study preferences persists to database."""
        LearningProfileService.get_or_create_default_profile(self.db, self.user_a.id)

        update_dto = LearningProfileUpdate(
            available_hours_per_day=6.5,
            preferred_study_time=PreferredStudyTime.EARLY_MORNING,
            learning_speed=LearningSpeed.FAST,
            difficulty_preference=DifficultyPreference.CHALLENGING,
            revision_frequency=RevisionFrequency.HIGH,
            daily_focus_capacity=360,
        )

        updated = LearningProfileService.update_profile(self.db, self.user_a.id, update_dto)

        self.assertEqual(updated.available_hours_per_day, 6.5)
        self.assertEqual(updated.preferred_study_time, "early_morning")
        self.assertEqual(updated.learning_speed, "fast")
        self.assertEqual(updated.difficulty_preference, "challenging")
        self.assertEqual(updated.revision_frequency, "high")
        self.assertEqual(updated.daily_focus_capacity, 360)

    def test_one_to_one_constraint(self):
        """Verifies that each user has exactly one learning profile record."""
        p1 = LearningProfileService.get_or_create_default_profile(self.db, self.user_a.id)
        p2 = LearningProfileService.get_or_create_default_profile(self.db, self.user_a.id)

        self.assertEqual(p1.id, p2.id)

        count = self.db.query(LearningProfile).filter(LearningProfile.user_id == self.user_a.id).count()
        self.assertEqual(count, 1)

    def test_get_scheduler_context(self):
        """Verifies generation of normalized mathematical parameters for Stage 15 AI Study Scheduler."""
        update_dto = LearningProfileUpdate(
            available_hours_per_day=5.0,
            learning_speed=LearningSpeed.SLOW,
            session_duration_minutes=50,
            break_duration_minutes=10,
        )
        LearningProfileService.update_profile(self.db, self.user_a.id, update_dto)

        ctx = LearningProfileService.get_scheduler_context(self.db, self.user_a.id)

        self.assertEqual(ctx["user_id"], self.user_a.id)
        self.assertEqual(ctx["daily_available_hours"], 5.0)
        self.assertEqual(ctx["speed_multiplier"], 1.35)  # slow pace gets 1.35x time buffer
        self.assertEqual(ctx["session_block_mins"], 50)
        self.assertEqual(ctx["break_block_mins"], 10)

    # ==================== AUTHENTICATION & USER ISOLATION TESTS ====================

    def test_get_current_user_valid_token(self):
        """get_current_user resolves the correct authenticated user from JWT."""
        mock_cred = MagicMock()
        mock_cred.credentials = self.token_a
        user = get_current_user(credentials=mock_cred, db=self.db)
        self.assertEqual(user.id, self.user_a.id)
        self.assertEqual(user.email, "alice@example.com")

    def test_get_current_user_missing_credentials(self):
        """get_current_user raises 401 when token is missing."""
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(credentials=None, db=self.db)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_get_current_user_invalid_token(self):
        """get_current_user raises 401 on malformed or forged token."""
        mock_cred = MagicMock()
        mock_cred.credentials = "forged.or.invalid.token"
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(credentials=mock_cred, db=self.db)
        self.assertEqual(ctx.exception.status_code, 401)

    def test_get_current_user_inactive_account(self):
        """get_current_user raises 403 on deactivated account."""
        mock_cred = MagicMock()
        mock_cred.credentials = self.token_inactive
        with self.assertRaises(HTTPException) as ctx:
            get_current_user(credentials=mock_cred, db=self.db)
        self.assertEqual(ctx.exception.status_code, 403)

    # ==================== API ROUTE HANDLER TESTS ====================

    def test_api_route_get_and_update_my_profile(self):
        """Test GET and PUT /learning-profile/me route handlers."""
        # 1. GET initial profile
        initial_profile = get_my_learning_profile(current_user=self.user_a, db=self.db)
        self.assertEqual(initial_profile.user_id, self.user_a.id)
        self.assertEqual(initial_profile.available_hours_per_day, 4.0)

        # 2. PUT updated preferences
        update_payload = LearningProfileUpdate(
            available_hours_per_day=7.5,
            preferred_study_time=PreferredStudyTime.MORNING,
            learning_speed=LearningSpeed.FAST,
            difficulty_preference=DifficultyPreference.CHALLENGING,
            revision_frequency=RevisionFrequency.HIGH
        )
        updated_profile = update_my_learning_profile(
            profile_update=update_payload,
            current_user=self.user_a,
            db=self.db
        )
        self.assertEqual(updated_profile.available_hours_per_day, 7.5)
        self.assertEqual(updated_profile.preferred_study_time, "morning")
        self.assertEqual(updated_profile.learning_speed, "fast")

    def test_api_route_user_isolation(self):
        """User A and User B cannot access or contaminate each other's profiles."""
        # Alice sets 8.0 hours
        update_alice = LearningProfileUpdate(available_hours_per_day=8.0, learning_speed=LearningSpeed.FAST)
        update_my_learning_profile(profile_update=update_alice, current_user=self.user_a, db=self.db)

        # Bob requests his profile
        bob_profile = get_my_learning_profile(current_user=self.user_b, db=self.db)

        # Confirm Bob's profile is isolated from Alice's updates
        self.assertEqual(bob_profile.user_id, self.user_b.id)
        self.assertEqual(bob_profile.available_hours_per_day, 4.0)
        self.assertEqual(bob_profile.learning_speed, "medium")

    def test_api_route_scheduler_context(self):
        """Test GET /learning-profile/scheduler-context route handler."""
        context = api_get_scheduler_context(current_user=self.user_a, db=self.db)
        self.assertEqual(context["user_id"], self.user_a.id)
        self.assertIn("speed_multiplier", context)
        self.assertIn("session_block_mins", context)


if __name__ == "__main__":
    unittest.main()
