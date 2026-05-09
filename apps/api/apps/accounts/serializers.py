from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from apps.taxonomy.models import EducationLevel, Interest, WorkspaceType

from .models import OTP, OTPKind, Profile, Role, User


class ProfileSerializer(serializers.ModelSerializer):
    workspace = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=WorkspaceType.objects.filter(is_active=True),
        allow_null=True,
        required=False,
    )
    education_level = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=EducationLevel.objects.filter(is_active=True),
        allow_null=True,
        required=False,
    )
    interests = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=Interest.objects.filter(is_active=True),
        many=True,
        required=False,
    )

    class Meta:
        model = Profile
        fields = (
            "first_name",
            "last_name",
            "birth_date",
            "gender",
            "workspace",
            "education_level",
            "interests",
            "country",
            "region",
            "telegram",
            "instagram",
            "avatar",
            "portfolio_url",
            "xp_total",
            "level",
            "streak_days",
        )
        read_only_fields = ("xp_total", "level", "streak_days")


class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "phone",
            "role",
            "email_verified_at",
            "phone_verified_at",
            "must_change_password",
            "is_active",
            "date_joined",
            "profile",
        )
        read_only_fields = (
            "id",
            "email_verified_at",
            "phone_verified_at",
            "must_change_password",
            "date_joined",
            "role",
        )


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    phone = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    birth_date = serializers.DateField()
    gender = serializers.CharField()
    workspace = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=WorkspaceType.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    education_level = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=EducationLevel.objects.filter(is_active=True),
        required=False,
        allow_null=True,
    )
    interests = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=Interest.objects.filter(is_active=True),
        many=True,
        required=False,
    )
    country = serializers.CharField(default="Uzbekistan")
    region = serializers.CharField(required=False, allow_blank=True)
    consent = serializers.BooleanField()

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def validate_consent(self, value: bool) -> bool:
        if not value:
            raise serializers.ValidationError("Maxfiylik shartlariga rozilik kerak.")
        return value

    def validate_email(self, value: str) -> str:
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Bu email bilan foydalanuvchi mavjud.")
        return value

    def create(self, validated):
        interests = validated.pop("interests", [])
        consent = validated.pop("consent", False)
        password = validated.pop("password")
        profile_fields = {
            k: validated.pop(k)
            for k in (
                "first_name",
                "last_name",
                "birth_date",
                "gender",
                "workspace",
                "education_level",
                "country",
                "region",
            )
            if k in validated
        }
        user = User.objects.create_user(
            email=validated["email"],
            password=password,
            phone=validated.get("phone", ""),
            role=Role.USER,
        )
        profile = Profile.objects.create(
            user=user,
            consent_at=timezone.now() if consent else None,
            **profile_fields,
        )
        if interests:
            profile.interests.set(interests)
        # Email verification is required before the user can log in.
        OTP.generate(target=user.email, kind=OTPKind.EMAIL, user=user)
        return user


class OTPRequestSerializer(serializers.Serializer):
    target = serializers.CharField()
    kind = serializers.ChoiceField(choices=OTPKind.choices)


class OTPVerifySerializer(serializers.Serializer):
    target = serializers.CharField()
    kind = serializers.ChoiceField(choices=OTPKind.choices)
    code = serializers.CharField()


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value
