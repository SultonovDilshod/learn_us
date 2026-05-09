"""Infocard, MnemonicCard, Article, Proverb."""
from django.db import models

from apps.common.models import BaseModel


class Difficulty(models.TextChoices):
    EASY = "easy", "Easy"
    MEDIUM = "medium", "Medium"
    HARD = "hard", "Hard"


class GenderTarget(models.TextChoices):
    ANY = "any", "Any"
    MALE = "male", "Male"
    FEMALE = "female", "Female"


class Infocard(BaseModel):
    """Asosiy qisqa bilim kartasi."""

    title_i18n = models.JSONField(default=dict)
    short_text_i18n = models.JSONField(default=dict)
    body_i18n = models.JSONField(default=dict, blank=True)

    category = models.ForeignKey(
        "taxonomy.Category", related_name="infocards", on_delete=models.PROTECT
    )
    topic = models.ForeignKey(
        "taxonomy.Topic",
        related_name="infocards",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    level = models.PositiveSmallIntegerField(default=1)  # 1..10
    difficulty = models.CharField(
        max_length=8, choices=Difficulty.choices, default=Difficulty.EASY
    )

    image = models.ImageField(upload_to="infocards/", blank=True, null=True)
    audio = models.FileField(upload_to="infocards/audio/", blank=True, null=True)
    video_url = models.URLField(blank=True)
    source = models.CharField(max_length=255, blank=True)
    keywords = models.JSONField(default=list, blank=True)

    target_workspaces = models.ManyToManyField(
        "taxonomy.WorkspaceType", related_name="infocards", blank=True
    )
    target_interests = models.ManyToManyField(
        "taxonomy.Interest", related_name="infocards", blank=True
    )
    target_gender = models.CharField(
        max_length=8, choices=GenderTarget.choices, default=GenderTarget.ANY
    )
    target_age_min = models.PositiveSmallIntegerField(null=True, blank=True)
    target_age_max = models.PositiveSmallIntegerField(null=True, blank=True)

    published = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)
    learned_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("category", "level")),
            models.Index(fields=("published",)),
        ]

    def __str__(self) -> str:  # pragma: no cover
        return self.title_i18n.get("uz", "") or str(self.id)


class MnemonicCard(BaseModel):
    """Savol-javob esda saqlash kartasi."""

    infocard = models.ForeignKey(
        Infocard, related_name="mnemonics", on_delete=models.CASCADE,
        null=True, blank=True,
    )
    question_i18n = models.JSONField(default=dict)
    answer_i18n = models.JSONField(default=dict)
    mnemonic_i18n = models.JSONField(default=dict, blank=True)
    image = models.ImageField(upload_to="mnemonics/", blank=True, null=True)
    audio = models.FileField(upload_to="mnemonics/audio/", blank=True, null=True)
    difficulty = models.CharField(
        max_length=8, choices=Difficulty.choices, default=Difficulty.EASY
    )
    level = models.PositiveSmallIntegerField(default=1)
    category = models.ForeignKey(
        "taxonomy.Category", related_name="mnemonics", on_delete=models.PROTECT
    )
    target_workspaces = models.ManyToManyField(
        "taxonomy.WorkspaceType", related_name="mnemonics", blank=True
    )

    class Meta:
        ordering = ("-created_at",)


class Article(BaseModel):
    title_i18n = models.JSONField(default=dict)
    summary_i18n = models.JSONField(default=dict, blank=True)
    body_i18n = models.JSONField(default=dict)
    cover = models.ImageField(upload_to="articles/", blank=True, null=True)
    author = models.CharField(max_length=128, blank=True)
    category = models.ForeignKey(
        "taxonomy.Category",
        related_name="articles",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    tags = models.JSONField(default=list, blank=True)
    read_minutes = models.PositiveSmallIntegerField(default=3)
    target_workspaces = models.ManyToManyField(
        "taxonomy.WorkspaceType", related_name="articles", blank=True
    )
    published = models.BooleanField(default=True)
    view_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("-created_at",)


class Proverb(BaseModel):
    text_i18n = models.JSONField(default=dict)
    meaning_i18n = models.JSONField(default=dict, blank=True)
    usage_i18n = models.JSONField(default=dict, blank=True)
    example_i18n = models.JSONField(default=dict, blank=True)
    category = models.ForeignKey(
        "taxonomy.Category",
        related_name="proverbs",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    class Meta:
        ordering = ("-created_at",)
