"""SM-2 algorithm unit tests."""
from apps.learning.services.sr import schedule_after


def test_first_correct_answer_sets_one_day():
    step = schedule_after(interval_days=0, ease_factor=2.5, repetitions=0, grade=4)
    assert step.interval_days == 1
    assert step.repetitions == 1
    assert step.ease_factor >= 2.5


def test_second_correct_answer_sets_three_days():
    step = schedule_after(interval_days=1, ease_factor=2.5, repetitions=1, grade=5)
    assert step.interval_days == 3
    assert step.repetitions == 2


def test_subsequent_correct_uses_ease_factor():
    step = schedule_after(interval_days=3, ease_factor=2.6, repetitions=2, grade=4)
    assert step.interval_days == round(3 * 2.6)
    assert step.repetitions == 3


def test_failure_resets_to_one_day_and_lowers_ef():
    step = schedule_after(interval_days=10, ease_factor=2.5, repetitions=4, grade=2)
    assert step.interval_days == 1
    assert step.repetitions == 0
    assert step.ease_factor < 2.5
    assert step.ease_factor >= 1.3


def test_ease_factor_floor_is_1_3():
    ef = 1.3
    for _ in range(20):
        step = schedule_after(interval_days=1, ease_factor=ef, repetitions=0, grade=0)
        ef = step.ease_factor
    assert ef >= 1.3
