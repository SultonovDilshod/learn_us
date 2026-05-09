from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.common.permissions import IsAdminOrReadOnly
from apps.learning.models import XPKind
from apps.learning.services import xp

from .models import Challenge, UserChallenge
from .serializers import ChallengeSerializer, UserChallengeSerializer


class ChallengeViewSet(viewsets.ModelViewSet):
    queryset = Challenge.objects.all().prefetch_related(
        "days__infocards", "days__mnemonic_cards"
    )
    serializer_class = ChallengeSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ("kind", "published")
    search_fields = ("title_i18n", "description_i18n")

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user.is_authenticated and self.request.user.role in {"super_admin", "admin", "moderator"}):
            qs = qs.filter(published=True)
        return qs

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def join(self, request, pk=None):
        challenge = self.get_object()
        uc, created = UserChallenge.objects.get_or_create(
            user=request.user, challenge=challenge
        )
        return Response(
            UserChallengeSerializer(uc).data,
            status=status.HTTP_201_CREATED if created else 200,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated], url_path=r"complete-day/(?P<day>\d+)")
    def complete_day(self, request, pk=None, day: str | None = None):
        challenge = self.get_object()
        try:
            uc = UserChallenge.objects.get(user=request.user, challenge=challenge)
        except UserChallenge.DoesNotExist:
            return Response({"detail": "Avval challenge'ga qo‘shiling."}, status=400)
        day_int = int(day or "0")
        if day_int < 1 or day_int > challenge.length_days:
            return Response({"detail": "Day index out of range"}, status=400)
        if day_int not in uc.completed_days:
            uc.completed_days = sorted(uc.completed_days + [day_int])
            uc.streak += 1
            uc.current_day = min(challenge.length_days, day_int + 1)
            if len(uc.completed_days) >= challenge.length_days:
                uc.finished_at = timezone.now()
            uc.save()
            xp.award(request.user, XPKind.CHALLENGE_DAY, meta={"challenge": str(challenge.id), "day": day_int})
            if uc.streak and uc.streak % 7 == 0:
                xp.award(request.user, XPKind.STREAK_BONUS, meta={"streak": uc.streak})
        return Response(UserChallengeSerializer(uc).data)


class MyChallengesViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserChallengeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserChallenge.objects.filter(user=self.request.user).select_related("challenge")
