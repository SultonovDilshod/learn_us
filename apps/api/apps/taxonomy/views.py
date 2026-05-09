from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from apps.common.permissions import IsAdminOrReadOnly

from .models import Category, EducationLevel, Interest, Language, Topic, WorkspaceType
from .serializers import (
    CategorySerializer,
    EducationLevelSerializer,
    InterestSerializer,
    LanguageSerializer,
    TopicSerializer,
    WorkspaceTypeSerializer,
)


class LanguageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Language.objects.all()
    serializer_class = LanguageSerializer
    permission_classes = [AllowAny]


class _BaseTaxonomyViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAdminOrReadOnly]
    lookup_field = "slug"


class WorkspaceTypeViewSet(_BaseTaxonomyViewSet):
    queryset = WorkspaceType.objects.filter(is_active=True)
    serializer_class = WorkspaceTypeSerializer

    def perform_create(self, serializer):
        serializer.save(is_custom=True, created_by=self.request.user)


class EducationLevelViewSet(_BaseTaxonomyViewSet):
    queryset = EducationLevel.objects.filter(is_active=True)
    serializer_class = EducationLevelSerializer


class InterestViewSet(_BaseTaxonomyViewSet):
    queryset = Interest.objects.filter(is_active=True)
    serializer_class = InterestSerializer


class CategoryViewSet(_BaseTaxonomyViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer


class TopicViewSet(_BaseTaxonomyViewSet):
    queryset = Topic.objects.filter(is_active=True).select_related("category")
    serializer_class = TopicSerializer
