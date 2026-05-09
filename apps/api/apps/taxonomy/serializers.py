from rest_framework import serializers

from .models import Category, EducationLevel, Interest, Language, Topic, WorkspaceType


class LanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Language
        fields = ("code", "name")


class _NamedSerializer(serializers.ModelSerializer):
    class Meta:
        fields = ("id", "slug", "name_i18n", "is_active")


class WorkspaceTypeSerializer(_NamedSerializer):
    class Meta(_NamedSerializer.Meta):
        model = WorkspaceType
        fields = (*_NamedSerializer.Meta.fields, "is_custom")


class EducationLevelSerializer(_NamedSerializer):
    class Meta(_NamedSerializer.Meta):
        model = EducationLevel


class InterestSerializer(_NamedSerializer):
    class Meta(_NamedSerializer.Meta):
        model = Interest


class CategorySerializer(_NamedSerializer):
    class Meta(_NamedSerializer.Meta):
        model = Category


class TopicSerializer(_NamedSerializer):
    class Meta(_NamedSerializer.Meta):
        model = Topic
        fields = (*_NamedSerializer.Meta.fields, "category")
