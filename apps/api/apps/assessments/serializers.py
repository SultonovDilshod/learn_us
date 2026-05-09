from rest_framework import serializers

from .models import Test, TestAttempt, TestChoice, TestQuestion


class TestChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestChoice
        fields = ("id", "text_i18n", "order")  # is_correct hidden from clients


class TestChoiceAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestChoice
        fields = ("id", "text_i18n", "is_correct", "order")


class TestQuestionSerializer(serializers.ModelSerializer):
    choices = TestChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = TestQuestion
        fields = ("id", "kind", "prompt_i18n", "points", "order", "choices")


class TestQuestionAdminSerializer(serializers.ModelSerializer):
    choices = TestChoiceAdminSerializer(many=True, read_only=True)

    class Meta:
        model = TestQuestion
        fields = (
            "id",
            "test",
            "kind",
            "prompt_i18n",
            "explanation_i18n",
            "points",
            "order",
            "correct_text",
            "choices",
        )


class TestSerializer(serializers.ModelSerializer):
    questions = TestQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Test
        fields = (
            "id",
            "title_i18n",
            "description_i18n",
            "kind",
            "time_limit_sec",
            "level",
            "category",
            "target_workspaces",
            "published",
            "questions",
            "created_at",
        )


class TestAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestAttempt
        fields = (
            "id",
            "test",
            "started_at",
            "finished_at",
            "score",
            "correct_count",
            "total_count",
            "elapsed_sec",
            "details",
        )
        read_only_fields = fields
