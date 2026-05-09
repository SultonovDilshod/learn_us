from django.db.models import Q
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.common.permissions import IsAdminOrReadOnly

from .filters import InfocardFilter, MnemonicCardFilter
from .models import Article, Infocard, MnemonicCard, Proverb
from .serializers import (
    ArticleSerializer,
    InfocardSerializer,
    MnemonicCardSerializer,
    ProverbSerializer,
)


class InfocardViewSet(viewsets.ModelViewSet):
    queryset = Infocard.objects.all().select_related("category", "topic")
    serializer_class = InfocardSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = InfocardFilter
    search_fields = ("title_i18n", "short_text_i18n", "body_i18n")
    ordering_fields = ("created_at", "view_count", "learned_count", "level")

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user.is_authenticated and self.request.user.role in {"super_admin", "admin", "moderator"}):
            qs = qs.filter(published=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def feed(self, request):
        """Personalised feed based on the caller's profile."""
        profile = getattr(request.user, "profile", None)
        qs = self.get_queryset().filter(published=True)
        if profile:
            workspace = profile.workspace
            interests = list(profile.interests.values_list("id", flat=True))
            preferred = Q()
            if workspace_id := getattr(workspace, "id", None):
                preferred |= Q(target_workspaces__id=workspace_id)
            if interests:
                preferred |= Q(target_interests__id__in=interests)
            if preferred:
                qs = qs.filter(preferred).distinct()
        qs = qs[:50]
        return Response(self.get_serializer(qs, many=True).data)


class MnemonicCardViewSet(viewsets.ModelViewSet):
    queryset = MnemonicCard.objects.all().select_related("category", "infocard")
    serializer_class = MnemonicCardSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = MnemonicCardFilter
    search_fields = ("question_i18n", "answer_i18n", "mnemonic_i18n")

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ("title_i18n", "summary_i18n", "body_i18n", "tags")
    filterset_fields = ("category", "published")

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user.is_authenticated and self.request.user.role in {"super_admin", "admin", "moderator"}):
            qs = qs.filter(published=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ProverbViewSet(viewsets.ModelViewSet):
    queryset = Proverb.objects.all()
    serializer_class = ProverbSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ("text_i18n", "meaning_i18n", "usage_i18n")
    filterset_fields = ("category",)


class PublicStatsView(viewsets.ViewSet):
    """Public counters shown on the landing page."""

    permission_classes = [AllowAny]

    def list(self, request):
        from apps.accounts.models import User

        return Response({
            "users": User.objects.count(),
            "infocards": Infocard.objects.filter(published=True).count(),
            "articles": Article.objects.filter(published=True).count(),
            "proverbs": Proverb.objects.count(),
            "mnemonics": MnemonicCard.objects.count(),
        })
