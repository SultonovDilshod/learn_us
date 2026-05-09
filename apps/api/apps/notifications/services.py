"""Audience filtering + dispatch."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils import timezone

from .models import Channel, Notification, NotificationDelivery

User = get_user_model()


def resolve_audience(filters: dict):
    qs = User.objects.filter(is_active=True)
    role = filters.get("role")
    if role:
        qs = qs.filter(role=role)
    workspace = filters.get("workspace")
    if workspace:
        qs = qs.filter(profile__workspace__slug=workspace)
    user_id = filters.get("user_id")
    if user_id:
        qs = qs.filter(id=user_id)
    inactive_days = filters.get("inactive_days")
    if inactive_days:
        cutoff = timezone.now() - timezone.timedelta(days=int(inactive_days))
        qs = qs.filter(last_seen_at__lt=cutoff)
    challenge = filters.get("challenge")
    if challenge:
        qs = qs.filter(challenges__challenge_id=challenge)
    return qs.distinct()


def dispatch(notification: Notification) -> int:
    audience = resolve_audience(notification.audience or {})
    deliveries = []
    for user in audience:
        for ch in notification.channels:
            deliveries.append(
                NotificationDelivery(notification=notification, user=user, channel=ch)
            )
            if ch == Channel.EMAIL and user.email:
                try:
                    send_mail(
                        subject=notification.title_i18n.get("uz", "TeachMe"),
                        message=notification.body_i18n.get("uz", ""),
                        from_email=None,
                        recipient_list=[user.email],
                        fail_silently=True,
                    )
                except Exception:
                    pass
            # SMS / Telegram dispatchers are stubs in the MVP.
    NotificationDelivery.objects.bulk_create(deliveries, batch_size=500)
    notification.sent_at = timezone.now()
    notification.save(update_fields=["sent_at"])
    return len(deliveries)
