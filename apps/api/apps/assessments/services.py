"""Scoring service."""
from __future__ import annotations

from typing import Iterable

from django.utils import timezone

from apps.learning.models import XPKind
from apps.learning.services import xp

from .models import QuestionKind, Test, TestAttempt, TestQuestion


def _normalize(value: str) -> str:
    return (value or "").strip().lower()


def _is_question_correct(question: TestQuestion, answer) -> bool:
    if question.kind == QuestionKind.SINGLE:
        try:
            choice_id = str(answer)
        except Exception:
            return False
        return question.choices.filter(id=choice_id, is_correct=True).exists()

    if question.kind in (QuestionKind.MULTI, QuestionKind.TRUE_FALSE):
        ids = {str(x) for x in (answer or [])}
        correct_ids = {
            str(c) for c in question.choices.filter(is_correct=True).values_list("id", flat=True)
        }
        return ids == correct_ids and bool(correct_ids)

    if question.kind in (QuestionKind.FILL, QuestionKind.SHORT):
        return _normalize(str(answer or "")) == _normalize(question.correct_text)

    if question.kind == QuestionKind.MATCH:
        # Expect dict {left_choice_id: right_choice_id}
        if not isinstance(answer, dict):
            return False
        # Pairs are encoded by sharing `order` between two choices for now.
        choices = list(question.choices.all())
        pairs = {str(c.id): c.order for c in choices}
        return all(pairs.get(k) == pairs.get(v) for k, v in answer.items())

    return False


def submit_attempt(*, user, test: Test, answers: Iterable[dict], elapsed_sec: int) -> TestAttempt:
    questions = list(test.questions.all().prefetch_related("choices"))
    by_id = {str(q.id): q for q in questions}
    correct = 0
    detail: dict[str, dict] = {}
    total_points = 0
    earned_points = 0
    for entry in answers or []:
        qid = str(entry.get("question"))
        question = by_id.get(qid)
        if not question:
            continue
        ok = _is_question_correct(question, entry.get("answer"))
        total_points += question.points
        if ok:
            correct += 1
            earned_points += question.points
        detail[qid] = {"correct": ok, "answer": entry.get("answer")}

    total = len(questions)
    score = (earned_points / total_points * 100.0) if total_points else 0.0

    attempt = TestAttempt.objects.create(
        user=user,
        test=test,
        finished_at=timezone.now(),
        score=score,
        correct_count=correct,
        total_count=total,
        elapsed_sec=elapsed_sec,
        details=detail,
    )

    if test.kind in ("timed", "level", "final", "challenge"):
        xp.award(user, XPKind.TEST_TIMED, meta={"test": str(test.id), "score": score})
    else:
        xp.award(user, XPKind.TEST_SIMPLE, meta={"test": str(test.id), "score": score})

    return attempt
