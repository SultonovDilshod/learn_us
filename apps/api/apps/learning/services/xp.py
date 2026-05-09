"""XP awarding + level recompute."""
from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from apps.accounts.models import Profile

from ..models import XP_AWARDS, Level, XPEvent, XPKind


def award(user, kind: str, *, amount: int | None = None, meta: dict | None = None) -> XPEvent:
    if kind not in XP_AWARDS and amount is None:
        raise ValueError(f"Unknown XP kind: {kind}")
    delta = amount if amount is not None else XP_AWARDS[kind]
    with transaction.atomic():
        event = XPEvent.objects.create(user=user, kind=kind, amount=delta, meta=meta or {})
        profile, _ = Profile.objects.select_for_update().get_or_create(user=user)
        profile.xp_total = (profile.xp_total or 0) + delta
        profile.level = level_for_xp(profile.xp_total)
        profile.last_activity_at = timezone.now()
        profile.save(update_fields=["xp_total", "level", "last_activity_at"])
    return event


def level_for_xp(xp: int) -> int:
    levels = list(Level.objects.order_by("rank"))
    if not levels:
        return 1
    current = levels[0].rank
    for lvl in levels:
        if xp >= lvl.min_xp:
            current = lvl.rank
        else:
            break
    return current
