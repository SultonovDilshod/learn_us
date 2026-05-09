"""Challenges, daily plan and per-user progress."""
from django.conf import settings
from django.db import models

from apps.common.models import BaseModel


class ChallengeKind(models.TextChoices):
    SEVEN = "7", "7 days quick"
    TEN = "10", "10 days"
    THIRTY = "30", "30 days exam"
    FORTY = "40", "40 days"
    HUNDRED = "100", "100 days"
    WORKSPACE = "workspace", "Workspace specific"


class Challenge(BaseModel):
    title_i18n = models.JSONField(default=dict)
    description_i18n = models.JSONField(default=dict, blank=True)
    kind = models.CharField(max_length=16, choices=ChallengeKind.choices, default=ChallengeKind.TEN)
    length_days = models.PositiveSmallIntegerField(default=10)
    target_workspaces = models.ManyToManyField(
        "taxonomy.WorkspaceType", related_name="challenges", blank=True
    )
    cover = models.ImageField(upload_to="challenges/", blank=True, null=True)
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ("-created_at",)


class ChallengeDay(models.Model):
    challenge = models.ForeignKey(
        Challenge, related_name="days", on_delete=models.CASCADE
    )
    day_index = models.PositiveSmallIntegerField()
    title_i18n = models.JSONField(default=dict, blank=True)
    infocards = models.ManyToManyField("content.Infocard", related_name="challenge_days", blank=True)
    mnemonic_cards = models.ManyToManyField(
        "content.MnemonicCard", related_name="challenge_days", blank=True
    )
    mini_test = models.ForeignKey(
        "assessments.Test",
        related_name="+",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    article = models.ForeignKey(
        "content.Article",
        related_name="+",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    class Meta:
        unique_together = ("challenge", "day_index")
        ordering = ("day_index",)


class UserChallenge(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="challenges", on_delete=models.CASCADE
    )
    challenge = models.ForeignKey(
        Challenge, related_name="participants", on_delete=models.CASCADE
    )
    started_at = models.DateTimeField(auto_now_add=True)
    current_day = models.PositiveSmallIntegerField(default=1)
    completed_days = models.JSONField(default=list, blank=True)
    streak = models.PositiveSmallIntegerField(default=0)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "challenge")
        ordering = ("-started_at",)

    @property
    def progress_pct(self) -> int:
        if not self.challenge.length_days:
            return 0
        return min(100, int(len(self.completed_days) / self.challenge.length_days * 100))
