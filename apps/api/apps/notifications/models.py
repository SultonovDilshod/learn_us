from django.conf import settings
from django.db import models

from apps.common.models import BaseModel


class Channel(models.TextChoices):
    IN_APP = "in_app", "In-app"
    EMAIL = "email", "Email"
    SMS = "sms", "SMS"
    TELEGRAM = "telegram", "Telegram"


class Notification(BaseModel):
    title_i18n = models.JSONField(default=dict)
    body_i18n = models.JSONField(default=dict)
    channels = models.JSONField(default=list)  # ["in_app", "email"]
    audience = models.JSONField(default=dict, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)


class NotificationDelivery(models.Model):
    notification = models.ForeignKey(
        Notification, related_name="deliveries", on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="notifications",
        on_delete=models.CASCADE,
    )
    channel = models.CharField(max_length=16, choices=Channel.choices)
    delivered_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=("user", "read_at"))]
        ordering = ("-delivered_at",)
