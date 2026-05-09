from rest_framework import serializers

from .models import Article, Infocard, MnemonicCard, Proverb


class InfocardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Infocard
        fields = (
            "id",
            "title_i18n",
            "short_text_i18n",
            "body_i18n",
            "category",
            "topic",
            "level",
            "difficulty",
            "image",
            "audio",
            "video_url",
            "source",
            "keywords",
            "target_workspaces",
            "target_interests",
            "target_gender",
            "target_age_min",
            "target_age_max",
            "published",
            "view_count",
            "learned_count",
            "created_at",
        )
        read_only_fields = ("view_count", "learned_count", "created_at")


class MnemonicCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = MnemonicCard
        fields = (
            "id",
            "infocard",
            "question_i18n",
            "answer_i18n",
            "mnemonic_i18n",
            "image",
            "audio",
            "difficulty",
            "level",
            "category",
            "target_workspaces",
            "created_at",
        )
        read_only_fields = ("created_at",)


class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = (
            "id",
            "title_i18n",
            "summary_i18n",
            "body_i18n",
            "cover",
            "author",
            "category",
            "tags",
            "read_minutes",
            "target_workspaces",
            "published",
            "view_count",
            "created_at",
        )
        read_only_fields = ("view_count", "created_at")


class ProverbSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proverb
        fields = (
            "id",
            "text_i18n",
            "meaning_i18n",
            "usage_i18n",
            "example_i18n",
            "category",
            "created_at",
        )
        read_only_fields = ("created_at",)
