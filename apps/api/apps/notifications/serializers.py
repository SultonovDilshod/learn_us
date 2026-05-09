from rest_framework import serializers

from .models import Notification, NotificationDelivery


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = (
            "id",
            "title_i18n",
            "body_i18n",
            "channels",
            "audience",
            "sent_at",
            "created_at",
        )
        read_only_fields = ("sent_at", "created_at")


class NotificationDeliverySerializer(serializers.ModelSerializer):
    title_i18n = serializers.JSONField(source="notification.title_i18n", read_only=True)
    body_i18n = serializers.JSONField(source="notification.body_i18n", read_only=True)

    class Meta:
        model = NotificationDelivery
        fields = (
            "id",
            "notification",
            "channel",
            "delivered_at",
            "read_at",
            "title_i18n",
            "body_i18n",
        )
