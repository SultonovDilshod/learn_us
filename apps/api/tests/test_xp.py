"""XP awarding + level recompute tests."""
import pytest
from django.core.management import call_command

from apps.accounts.models import Profile, User
from apps.learning.models import XPKind
from apps.learning.services import xp


@pytest.fixture
def levels(db):
    call_command("loaddata", "fixtures/levels.json")


@pytest.mark.django_db
def test_award_creates_event_and_updates_profile(levels):
    user = User.objects.create_user(email="u@test.local", password="x")
    Profile.objects.create(user=user, first_name="A", last_name="B")

    xp.award(user, XPKind.INFOCARD_LEARNED)
    user.refresh_from_db()
    user.profile.refresh_from_db()
    assert user.profile.xp_total == 5
    assert user.profile.level == 1


@pytest.mark.django_db
def test_level_advances_with_enough_xp(levels):
    user = User.objects.create_user(email="u2@test.local", password="x")
    Profile.objects.create(user=user, first_name="A", last_name="B")

    xp.award(user, XPKind.STREAK_BONUS, amount=120)  # crosses to level 2
    user.profile.refresh_from_db()
    assert user.profile.level == 2
