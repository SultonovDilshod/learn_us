"""SM-2 spaced repetition algorithm.

Public surface:
    grade_card(schedule, grade) -> ReviewSchedule    (mutates and saves)
    schedule_after(prev_interval, ef, repetitions, grade) -> (interval, ef, reps)
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta

from django.utils import timezone


@dataclass(frozen=True)
class SRStep:
    interval_days: int
    ease_factor: float
    repetitions: int


def schedule_after(
    interval_days: int, ease_factor: float, repetitions: int, grade: int
) -> SRStep:
    """Pure SM-2 step. ``grade`` is 0..5."""
    grade = max(0, min(5, int(grade)))
    if grade < 3:
        return SRStep(interval_days=1, ease_factor=max(1.3, ease_factor - 0.2), repetitions=0)

    if repetitions == 0:
        new_interval = 1
    elif repetitions == 1:
        new_interval = 3
    else:
        new_interval = max(1, round(interval_days * ease_factor))

    new_ef = ease_factor + (0.1 - (5 - grade) * (0.08 + (5 - grade) * 0.02))
    new_ef = max(1.3, new_ef)
    return SRStep(interval_days=new_interval, ease_factor=new_ef, repetitions=repetitions + 1)


def grade_card(schedule, grade: int):
    step = schedule_after(
        schedule.interval_days, schedule.ease_factor, schedule.repetitions, grade
    )
    schedule.interval_days = step.interval_days
    schedule.ease_factor = step.ease_factor
    schedule.repetitions = step.repetitions
    schedule.last_grade = max(0, min(5, int(grade)))
    schedule.last_reviewed_at = timezone.now()
    schedule.due_at = schedule.last_reviewed_at + timedelta(days=step.interval_days)
    schedule.save()
    return schedule
