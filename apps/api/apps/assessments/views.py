from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.common.permissions import IsAdminOrReadOnly

from .models import Test, TestAttempt
from .serializers import TestAttemptSerializer, TestSerializer
from .services import submit_attempt


class TestViewSet(viewsets.ModelViewSet):
    queryset = Test.objects.all().prefetch_related("questions__choices")
    serializer_class = TestSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ("kind", "level", "category", "published")
    search_fields = ("title_i18n", "description_i18n")

    def get_queryset(self):
        qs = super().get_queryset()
        if not (self.request.user.is_authenticated and self.request.user.role in {"super_admin", "admin", "moderator"}):
            qs = qs.filter(published=True)
        return qs

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def submit(self, request, pk=None):
        test = self.get_object()
        answers = request.data.get("answers", [])
        elapsed = int(request.data.get("elapsed_sec", 0))
        attempt = submit_attempt(
            user=request.user, test=test, answers=answers, elapsed_sec=elapsed
        )
        return Response(TestAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class TestAttemptViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TestAttemptSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return TestAttempt.objects.filter(user=self.request.user)
