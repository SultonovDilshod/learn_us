"""Tests, questions, choices, attempts."""
from django.conf import settings
from django.db import models

from apps.common.models import BaseModel


class TestKind(models.TextChoices):
    SIMPLE = "simple", "Simple"
    TIMED = "timed", "Timed"
    LEVEL = "level", "Level"
    CHALLENGE = "challenge", "Challenge"
    TOPIC = "topic", "Topic"
    FINAL = "final", "Final"
    RANDOM = "random", "Random"
    WORKSPACE = "workspace", "Workspace"


class QuestionKind(models.TextChoices):
    SINGLE = "single", "Single choice"
    MULTI = "multi", "Multiple choice"
    TRUE_FALSE = "true_false", "True / False"
    FILL = "fill", "Fill in the blank"
    MATCH = "match", "Match"
    SHORT = "short", "Short answer"


class Test(BaseModel):
    title_i18n = models.JSONField(default=dict)
    description_i18n = models.JSONField(default=dict, blank=True)
    kind = models.CharField(max_length=16, choices=TestKind.choices, default=TestKind.SIMPLE)
    time_limit_sec = models.PositiveIntegerField(default=0)
    level = models.PositiveSmallIntegerField(default=1)
    category = models.ForeignKey(
        "taxonomy.Category",
        related_name="tests",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    target_workspaces = models.ManyToManyField(
        "taxonomy.WorkspaceType", related_name="tests", blank=True
    )
    published = models.BooleanField(default=True)

    class Meta:
        ordering = ("-created_at",)


class TestQuestion(BaseModel):
    test = models.ForeignKey(Test, related_name="questions", on_delete=models.CASCADE)
    kind = models.CharField(max_length=16, choices=QuestionKind.choices, default=QuestionKind.SINGLE)
    prompt_i18n = models.JSONField(default=dict)
    explanation_i18n = models.JSONField(default=dict, blank=True)
    points = models.PositiveSmallIntegerField(default=1)
    order = models.PositiveSmallIntegerField(default=0)
    correct_text = models.CharField(max_length=255, blank=True)  # for fill/short

    class Meta:
        ordering = ("order", "created_at")


class TestChoice(BaseModel):
    question = models.ForeignKey(
        TestQuestion, related_name="choices", on_delete=models.CASCADE
    )
    text_i18n = models.JSONField(default=dict)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("order",)


class TestAttempt(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="test_attempts", on_delete=models.CASCADE
    )
    test = models.ForeignKey(Test, related_name="attempts", on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(default=0.0)
    correct_count = models.PositiveIntegerField(default=0)
    total_count = models.PositiveIntegerField(default=0)
    elapsed_sec = models.PositiveIntegerField(default=0)
    details = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ("-started_at",)
