from datetime import timedelta

from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.content.models import Infocard
from apps.content.serializers import InfocardSerializer

from .models import LearnedCard, LearnedState, Level, ReviewSchedule, XPEvent, XPKind
from .serializers import (
    LearnedCardSerializer,
    LevelSerializer,
    ReviewScheduleSerializer,
    XPEventSerializer,
)
from .services import sr, xp


class LearnedCardViewSet(viewsets.ModelViewSet):
    serializer_class = LearnedCardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return LearnedCard.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        infocard_id = request.data.get("infocard")
        state = request.data.get("state", LearnedState.LEARNED)
        if not infocard_id:
            return Response({"detail": "infocard is required"}, status=400)
        try:
            card = Infocard.objects.get(pk=infocard_id, published=True)
        except Infocard.DoesNotExist:
            return Response({"detail": "Infocard not found"}, status=404)

        obj, created = LearnedCard.objects.update_or_create(
            user=request.user, infocard=card, defaults={"state": state}
        )
        if state == LearnedState.LEARNED:
            xp.award(request.user, XPKind.INFOCARD_LEARNED, meta={"infocard": str(card.id)})
            Infocard.objects.filter(pk=card.id).update(learned_count=card.learned_count + 1)
            ReviewSchedule.objects.update_or_create(
                user=request.user,
                infocard=card,
                defaults={
                    "interval_days": 1,
                    "ease_factor": 2.5,
                    "repetitions": 0,
                    "due_at": timezone.now() + timedelta(days=1),
                },
            )
        elif state == LearnedState.LATER:
            ReviewSchedule.objects.update_or_create(
                user=request.user,
                infocard=card,
                defaults={
                    "interval_days": 1,
                    "due_at": timezone.now() + timedelta(hours=8),
                },
            )

        ser = self.get_serializer(obj)
        return Response(ser.data, status=status.HTTP_201_CREATED if created else 200)


class ReviewViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["get"])
    def queue(self, request):
        now = timezone.now()
        sched = (
            ReviewSchedule.objects.filter(user=request.user, due_at__lte=now)
            .select_related("infocard")
            .order_by("due_at")[:50]
        )
        cards = [s.infocard for s in sched]
        return Response({
            "due": ReviewScheduleSerializer(sched, many=True).data,
            "cards": InfocardSerializer(cards, many=True).data,
        })

    @action(detail=False, methods=["post"])
    def grade(self, request):
        infocard_id = request.data.get("infocard")
        grade = int(request.data.get("grade", 0))
        try:
            schedule = ReviewSchedule.objects.get(
                user=request.user, infocard_id=infocard_id
            )
        except ReviewSchedule.DoesNotExist:
            return Response({"detail": "schedule not found"}, status=404)
        sr.grade_card(schedule, grade)
        return Response(ReviewScheduleSerializer(schedule).data)


class XPViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = XPEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return XPEvent.objects.filter(user=self.request.user).order_by("-created_at")[:200]


class LevelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Level.objects.all().order_by("rank")
    serializer_class = LevelSerializer
    permission_classes = [IsAuthenticated]
