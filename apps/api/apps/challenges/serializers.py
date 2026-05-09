from rest_framework import serializers

from .models import Challenge, ChallengeDay, UserChallenge


class ChallengeDaySerializer(serializers.ModelSerializer):
    class Meta:
        model = ChallengeDay
        fields = (
            "id",
            "day_index",
            "title_i18n",
            "infocards",
            "mnemonic_cards",
            "mini_test",
            "article",
        )


class ChallengeSerializer(serializers.ModelSerializer):
    days = ChallengeDaySerializer(many=True, read_only=True)

    class Meta:
        model = Challenge
        fields = (
            "id",
            "title_i18n",
            "description_i18n",
            "kind",
            "length_days",
            "target_workspaces",
            "cover",
            "published",
            "days",
            "created_at",
        )


class UserChallengeSerializer(serializers.ModelSerializer):
    progress_pct = serializers.IntegerField(read_only=True)

    class Meta:
        model = UserChallenge
        fields = (
            "id",
            "challenge",
            "started_at",
            "current_day",
            "completed_days",
            "streak",
            "finished_at",
            "progress_pct",
        )
        read_only_fields = fields
