"""Learned cards, spaced repetition schedule, XP events and levels."""
from django.conf import settings
from django.db import models


class LearnedState(models.TextChoices):
    LEARNED = "learned", "Learned"
    LATER = "later", "Later"
    HARD = "hard", "Hard"
    FAVORITE = "favorite", "Favorite"


class LearnedCard(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="learned_cards", on_delete=models.CASCADE
    )
    infocard = models.ForeignKey(
        "content.Infocard", related_name="learners", on_delete=models.CASCADE
    )
    state = models.CharField(
        max_length=12, choices=LearnedState.choices, default=LearnedState.LEARNED
    )
    learned_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "infocard")
        indexes = [models.Index(fields=("user", "state"))]


class ReviewSchedule(models.Model):
    """SM-2 schedule per user/card."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="review_schedule", on_delete=models.CASCADE
    )
    infocard = models.ForeignKey(
        "content.Infocard", related_name="schedules", on_delete=models.CASCADE
    )
    interval_days = models.PositiveSmallIntegerField(default=1)
    ease_factor = models.FloatField(default=2.5)
    repetitions = models.PositiveSmallIntegerField(default=0)
    last_grade = models.PositiveSmallIntegerField(default=0)
    last_reviewed_at = models.DateTimeField(null=True, blank=True)
    due_at = models.DateTimeField(db_index=True)

    class Meta:
        unique_together = ("user", "infocard")
        indexes = [models.Index(fields=("user", "due_at"))]


class XPKind(models.TextChoices):
    INFOCARD_READ = "infocard_read", "Infocard read"
    INFOCARD_LEARNED = "infocard_learned", "Infocard learned"
    MNEMONIC_DONE = "mnemonic_done", "Mnemonic done"
    TEST_SIMPLE = "test_simple", "Test (simple)"
    TEST_TIMED = "test_timed", "Test (timed)"
    CHALLENGE_DAY = "challenge_day", "Challenge day"
    ARTICLE_READ = "article_read", "Article read"
    STREAK_BONUS = "streak_bonus", "Streak bonus"


XP_AWARDS = {
    XPKind.INFOCARD_READ: 2,
    XPKind.INFOCARD_LEARNED: 5,
    XPKind.MNEMONIC_DONE: 3,
    XPKind.TEST_SIMPLE: 10,
    XPKind.TEST_TIMED: 20,
    XPKind.CHALLENGE_DAY: 25,
    XPKind.ARTICLE_READ: 5,
    XPKind.STREAK_BONUS: 50,
}


class XPEvent(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="xp_events", on_delete=models.CASCADE
    )
    kind = models.CharField(max_length=32, choices=XPKind.choices)
    amount = models.PositiveSmallIntegerField()
    meta = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)


class Level(models.Model):
    """1..10 — seeded from fixture."""

    rank = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=64)
    min_xp = models.PositiveIntegerField()
    max_xp = models.PositiveIntegerField()

    class Meta:
        ordering = ("rank",)

    def __str__(self) -> str:  # pragma: no cover
        return f"L{self.rank} {self.name}"
