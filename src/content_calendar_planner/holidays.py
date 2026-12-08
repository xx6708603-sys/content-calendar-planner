"""Built-in holiday and marketing calendar.

Two kinds of entries are supported:
- fixed dates (same month/day every year), e.g. Valentine's Day on Feb 14
- rule-based dates (nth / last weekday of a month, or an offset from one),
  e.g. Mother's Day on the second Sunday of May, Black Friday one day
  after US Thanksgiving.
Lunar-calendar festivals (Spring Festival, Mid-Autumn, Qixi) are deliberately
excluded: their Gregorian dates move every year and would need a lunar
conversion table this zero-dependency package does not bundle.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class Holiday:
    name: str
    date: date
    category: str  # "holiday" | "marketing" | "awareness"
    lead_days: int = 7  # suggested content lead time before the date

    def days_until(self, on: date) -> int:
        return (self.date - on).days


@dataclass(frozen=True)
class _Fixed:
    name: str
    month: int
    day: int
    category: str
    lead_days: int


@dataclass(frozen=True)
class _Rule:
    name: str
    month: int
    weekday: int  # Monday=0 .. Sunday=6
    nth: int  # 1..4, or -1 for last
    category: str
    lead_days: int
    offset_days: int = 0


_FIXED: tuple[_Fixed, ...] = (
    _Fixed("New Year's Day", 1, 1, "holiday", 7),
    _Fixed("Valentine's Day", 2, 14, "marketing", 14),
    _Fixed("International Women's Day", 3, 8, "marketing", 14),
    _Fixed("April Fools' Day", 4, 1, "marketing", 7),
    _Fixed("Earth Day", 4, 22, "awareness", 7),
    _Fixed("Labour Day", 5, 1, "holiday", 7),
    _Fixed("Children's Day", 6, 1, "marketing", 10),
    _Fixed("618 Shopping Festival", 6, 18, "marketing", 21),
    _Fixed("Teachers' Day (CN)", 9, 10, "marketing", 7),
    _Fixed("National Day (CN)", 10, 1, "holiday", 10),
    _Fixed("Halloween", 10, 31, "marketing", 14),
    _Fixed("Singles' Day 11.11", 11, 11, "marketing", 21),
    _Fixed("Double 12 Shopping Festival", 12, 12, "marketing", 14),
    _Fixed("Christmas", 12, 25, "marketing", 21),
    _Fixed("New Year's Eve", 12, 31, "marketing", 7),
)

_RULES: tuple[_Rule, ...] = (
    _Rule("Mother's Day", 5, 6, 2, "marketing", 14),
    _Rule("Father's Day", 6, 6, 3, "marketing", 14),
    _Rule("US Thanksgiving", 11, 3, 4, "holiday", 10),
    _Rule("Black Friday", 11, 3, 4, "marketing", 21, offset_days=1),
    _Rule("Cyber Monday", 11, 3, 4, "marketing", 21, offset_days=4),
)


def nth_weekday_of_month(year: int, month: int, weekday: int, nth: int) -> date:
    """Return the nth (1..4) or last (-1) given weekday of a month."""
    if not 0 <= weekday <= 6:
        raise ValueError("weekday must be in 0..6 (Monday..Sunday)")
    if nth == -1:
        if month == 12:
            last = date(year, 12, 31)
        else:
            last = date(year, month + 1, 1) - timedelta(days=1)
        return last - timedelta(days=(last.weekday() - weekday) % 7)
    if not 1 <= nth <= 4:
        raise ValueError("nth must be 1..4 or -1 for last")
    first = date(year, month, 1)
    delta = (weekday - first.weekday()) % 7 + 7 * (nth - 1)
    return first + timedelta(days=delta)


def holidays_for_year(year: int) -> list[Holiday]:
    result: list[Holiday] = []
    for entry in _FIXED:
        result.append(Holiday(entry.name, date(year, entry.month, entry.day),
                              entry.category, entry.lead_days))
    for rule in _RULES:
        base = nth_weekday_of_month(year, rule.month, rule.weekday, rule.nth)
        result.append(Holiday(rule.name, base + timedelta(days=rule.offset_days),
                              rule.category, rule.lead_days))
    result.sort(key=lambda h: (h.date, h.name))
    return result


def holidays_between(start: date, end: date) -> list[Holiday]:
    if end < start:
        raise ValueError("end must not be before start")
    result: list[Holiday] = []
    for year in range(start.year, end.year + 1):
        for holiday in holidays_for_year(year):
            if start <= holiday.date <= end:
                result.append(holiday)
    return result


def upcoming(on: date, within_days: int = 30) -> list[Holiday]:
    """Holidays in [on, on + within_days], soonest first."""
    if within_days < 0:
        raise ValueError("within_days must be >= 0")
    return holidays_between(on, on + timedelta(days=within_days))


def next_holiday(on: date) -> Holiday:
    """The first holiday on or after ``on`` (rolls into next year)."""
    found = holidays_between(on, date(on.year, 12, 31))
    if found:
        return found[0]
    return holidays_for_year(on.year + 1)[0]


def prep_window(holiday: Holiday) -> tuple[date, date]:
    """Suggested content-prep window: [date - lead_days, date]."""
    return holiday.date - timedelta(days=holiday.lead_days), holiday.date


def holidays_needing_prep(on: date) -> list[Holiday]:
    """Holidays whose prep window includes ``on`` (publish-prep time now)."""
    result: list[Holiday] = []
    for holiday in upcoming(on, within_days=30):
        start, end = prep_window(holiday)
        if start <= on <= end:
            result.append(holiday)
    return result
