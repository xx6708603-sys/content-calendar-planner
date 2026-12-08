"""Content gap analysis over a planned period."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .planner import Slot


@dataclass(frozen=True)
class GapReport:
    start: date
    end: date
    total_days: int
    total_slots: int
    filled_slots: int
    empty_slots: int
    empty_dates: tuple[date, ...]  # cadence dates with no filled slot
    silent_dates: tuple[date, ...]  # calendar dates with no slot at all
    by_category: dict[str, int]
    by_platform: dict[str, int]
    imbalanced_categories: tuple[str, ...]  # share below half the fair share
    missing_categories: tuple[str, ...]  # expected categories with zero items
    longest_silent_streak: int  # longest run of consecutive dates with no filled slot

    @property
    def fill_rate(self) -> float:
        if self.total_slots == 0:
            return 0.0
        return self.filled_slots / self.total_slots


def _longest_streak(filled_dates: set[date], start: date, end: date) -> int:
    best = 0
    run = 0
    current = start
    while current <= end:
        if current in filled_dates:
            run = 0
        else:
            run += 1
            best = max(best, run)
        current += timedelta(days=1)
    return best


def analyze(slots: list[Slot], start: date, end: date,
            expected_categories: list[str] | None = None) -> GapReport:
    """Analyze coverage of ``slots`` within [start, end].

    A category is "imbalanced" when it has at least one item but its share
    of filled slots is below half of an even split across the categories
    present (or across expected categories when supplied). Expected
    categories with zero filled items are reported as missing.
    """
    if end < start:
        raise ValueError("end must not be before start")
    in_range = [s for s in slots if start <= s.date <= end]
    filled = [s for s in in_range if s.filled]

    slot_dates = {s.date for s in in_range}
    filled_dates = {s.date for s in filled}
    empty_dates = tuple(sorted(slot_dates - filled_dates))

    silent: list[date] = []
    current = start
    while current <= end:
        if current not in slot_dates:
            silent.append(current)
        current += timedelta(days=1)

    by_category: dict[str, int] = {}
    for slot in filled:
        if slot.category:
            by_category[slot.category] = by_category.get(slot.category, 0) + 1
    by_category = dict(sorted(by_category.items()))

    by_platform: dict[str, int] = {}
    for slot in filled:
        by_platform[slot.platform] = by_platform.get(slot.platform, 0) + 1
    by_platform = dict(sorted(by_platform.items()))

    expected = list(expected_categories or [])
    missing = tuple(c for c in expected if by_category.get(c, 0) == 0)
    universe = expected if expected else list(by_category)
    imbalanced: list[str] = []
    if filled and len(universe) > 1:
        fair_share = 1.0 / len(universe)
        for category in universe:
            count = by_category.get(category, 0)
            if count > 0 and count / len(filled) < fair_share / 2:
                imbalanced.append(category)

    return GapReport(
        start=start,
        end=end,
        total_days=(end - start).days + 1,
        total_slots=len(in_range),
        filled_slots=len(filled),
        empty_slots=len(in_range) - len(filled),
        empty_dates=empty_dates,
        silent_dates=tuple(silent),
        by_category=by_category,
        by_platform=by_platform,
        imbalanced_categories=tuple(imbalanced),
        missing_categories=missing,
        longest_silent_streak=_longest_streak(filled_dates, start, end),
    )


def category_shares(report: GapReport) -> dict[str, float]:
    if report.filled_slots == 0:
        return {}
    return {cat: count / report.filled_slots for cat, count in report.by_category.items()}
