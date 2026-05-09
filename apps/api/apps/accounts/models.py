"""User, Profile and OTP models."""
from __future__ import annotations

import secrets
import string
import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


class Role(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    ADMIN = "admin", "Admin"
    MODERATOR = "moderator", "Moderator"
    USER = "user", "User"


class Gender(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    OTHER = "other", "Other"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, email: str, password: str | None, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email: str, password: str | None = None, **extra):
        extra.setdefault("role", Role.USER)
        return self._create_user(email, password, **extra)

    def create_superuser(self, email: str, password: str | None = None, **extra):
        extra.update(
            is_staff=True, is_superuser=True, role=Role.SUPER_ADMIN
        )
        return self._create_user(email, password, **extra)


class User(AbstractUser):
    """Custom user — email is the username."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=32, blank=True)
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.USER)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    phone_verified_at = models.DateTimeField(null=True, blank=True)
    must_change_password = models.BooleanField(default=False)
    last_seen_at = models.DateTimeField(null=True, blank=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    class Meta:
        ordering = ("-date_joined",)

    def __str__(self) -> str:  # pragma: no cover
        return self.email


class Profile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="profile"
    )
    first_name = models.CharField(max_length=64)
    last_name = models.CharField(max_length=64)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=8, choices=Gender.choices, blank=True)
    workspace = models.ForeignKey(
        "taxonomy.WorkspaceType",
        related_name="profiles",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    education_level = models.ForeignKey(
        "taxonomy.EducationLevel",
        related_name="profiles",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    interests = models.ManyToManyField(
        "taxonomy.Interest", related_name="profiles", blank=True
    )
    country = models.CharField(max_length=64, default="Uzbekistan")
    region = models.CharField(max_length=64, blank=True)
    telegram = models.CharField(max_length=64, blank=True)
    instagram = models.CharField(max_length=64, blank=True)
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    portfolio_url = models.URLField(blank=True)
    consent_at = models.DateTimeField(null=True, blank=True)

    xp_total = models.PositiveIntegerField(default=0)
    level = models.PositiveSmallIntegerField(default=1)
    streak_days = models.PositiveIntegerField(default=0)
    last_activity_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:  # pragma: no cover
        return f"{self.first_name} {self.last_name}".strip() or self.user.email


class OTPKind(models.TextChoices):
    EMAIL = "email", "Email"
    PHONE = "phone", "Phone"


class OTP(models.Model):
    """One-time password for email or phone verification."""

    user = models.ForeignKey(
        User, related_name="otps", on_delete=models.CASCADE, null=True, blank=True
    )
    target = models.CharField(max_length=128)  # email address or phone number
    kind = models.CharField(max_length=8, choices=OTPKind.choices)
    code = models.CharField(max_length=8)
    consumed_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=("target", "kind"))]

    @classmethod
    def generate(cls, *, target: str, kind: str, user: User | None = None) -> "OTP":
        code = "".join(secrets.choice(string.digits) for _ in range(6))
        return cls.objects.create(
            user=user,
            target=target,
            kind=kind,
            code=code,
            expires_at=timezone.now() + timezone.timedelta(minutes=10),
        )

    def is_valid(self, code: str) -> bool:
        return (
            self.code == code
            and self.consumed_at is None
            and self.expires_at > timezone.now()
        )
