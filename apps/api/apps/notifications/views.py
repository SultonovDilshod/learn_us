from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.common.permissions import IsAdmin

from .models import Notification, NotificationDelivery
from .serializers import NotificationDeliverySerializer, NotificationSerializer
from .services import dispatch


class NotificationAdminViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all().order_by("-created_at")
    serializer_class = NotificationSerializer
    permission_classes = [IsAdmin]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def send(self, request, pk=None):
        notification = self.get_object()
        count = dispatch(notification)
        return Response({"delivered": count}, status=status.HTTP_200_OK)


class MyNotificationsViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationDeliverySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return NotificationDelivery.objects.filter(user=self.request.user).select_related(
            "notification"
        )

    @action(detail=True, methods=["post"])
    def read(self, request, pk=None):
        delivery = self.get_object()
        delivery.read_at = timezone.now()
        delivery.save(update_fields=["read_at"])
        return Response({"detail": "ok"})
