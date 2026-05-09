from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count
from django.utils import timezone
from rest_framework.permissions import AllowAny, IsAuthenticated  # noqa: F401
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assessments.models import Test, TestAttempt
from apps.challenges.models import UserChallenge
from apps.common.permissions import IsAdmin
from apps.content.models import Article, Infocard, MnemonicCard

User = get_user_model()


class AdminDashboardView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request):
        today = timezone.now().date()
        last_24h = timezone.now() - timedelta(hours=24)
        last_7d = timezone.now() - timedelta(days=7)

        return Response({
            "users_total": User.objects.count(),
            "users_today": User.objects.filter(date_joined__date=today).count(),
            "users_active_24h": User.objects.filter(last_seen_at__gte=last_24h).count(),
            "users_active_7d": User.objects.filter(last_seen_at__gte=last_7d).count(),
            "infocards_published": Infocard.objects.filter(published=True).count(),
            "mnemonics": MnemonicCard.objects.count(),
            "articles_published": Article.objects.filter(published=True).count(),
            "tests": Test.objects.filter(published=True).count(),
            "test_attempts_7d": TestAttempt.objects.filter(started_at__gte=last_7d).count(),
            "challenge_participants": UserChallenge.objects.count(),
            "by_role": dict(
                User.objects.values_list("role").annotate(c=Count("id")).values_list("role", "c")
            ),
            "by_workspace": list(
                User.objects.values("profile__workspace__slug")
                .annotate(c=Count("id"))
                .order_by("-c")[:20]
            ),
            "by_region": list(
                User.objects.values("profile__region")
                .annotate(c=Count("id"))
                .order_by("-c")[:20]
            ),
            "level_distribution": list(
                User.objects.values("profile__level")
                .annotate(c=Count("id"))
                .order_by("profile__level")
            ),
            "top_infocards": list(
                Infocard.objects.order_by("-learned_count")
                .values("id", "title_i18n", "learned_count")[:10]
            ),
        })


class PublicLandingView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            "users": User.objects.count(),
            "infocards": Infocard.objects.filter(published=True).count(),
            "mnemonics": MnemonicCard.objects.count(),
            "articles": Article.objects.filter(published=True).count(),
            "tests": Test.objects.filter(published=True).count(),
        })
