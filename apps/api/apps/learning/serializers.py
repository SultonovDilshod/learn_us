from rest_framework import serializers

from .models import LearnedCard, Level, ReviewSchedule, XPEvent


class LearnedCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = LearnedCard
        fields = ("id", "infocard", "state", "learned_at")
        read_only_fields = ("learned_at",)


class ReviewScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewSchedule
        fields = (
            "id",
            "infocard",
            "interval_days",
            "ease_factor",
            "repetitions",
            "last_grade",
            "last_reviewed_at",
            "due_at",
        )
        read_only_fields = fields


class XPEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = XPEvent
        fields = ("id", "kind", "amount", "meta", "created_at")


class LevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Level
        fields = ("rank", "name", "min_xp", "max_xp")
