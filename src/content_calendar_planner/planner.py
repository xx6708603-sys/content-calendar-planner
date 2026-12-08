"""Publishing cadence planning: turn a per-platform rhythm into dated slots."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .topics import Topic, TopicLibrary, TopicStatus

# Default weekday spreads for "N posts per week" cadences (Mon=0 .. Sun=6).
_SPREADS: dict[int, tuple[int, ...]] = {
    1: (0,),
    2: (0, 3),
    3: (0, 2, 4),
    4: (0, 1, 3, 4),
    5: (0, 1, 2, 3, 4),
    6: (0, 1, 2, 3, 4, 5),
    7: (0, 1, 2, 3, 4, 5, 6),
}


@dataclass(frozen=True)
class PlatformCadence:
    platform: str
    weekdays: tuple[int, ...]

    def __post_init__(self) -> None:
        if not self.platform.strip():
            raise ValueError("platform must not be empty")
        if not self.weekdays:
            raise ValueError("weekdays must not be empty")
        for day in self.weekdays:
            if not 0 <= day <= 6:
                raise ValueError("weekdays must be in 0..6 (Monday..Sunday)")
        object.__setattr__(self, "weekdays", tuple(sorted(set(self.weekdays))))

    @property
    def per_week(self) -> int:
        return len(self.weekdays)

    @classmethod
    def per_week_count(cls, platform: str, count: int) -> "PlatformCadence":
        if count not in _SPREADS:
            raise ValueError("count must be between 1 and 7")
        return cls(platform=platform, weekdays=_SPREADS[count])


@dataclass(frozen=True)
class Slot:
    date: date
    platform: str
    topic_id: str | None = None
    title: str = ""
    category: str = ""

    @property
    def filled(self) -> bool:
        return self.topic_id is not None


def generate_slots(cadences: list[PlatformCadence], start: date, end: date) -> list[Slot]:
    """All publishing slots in [start, end] for the given cadences, unfilled."""
    if end < start:
        raise ValueError("end must not be before start")
    slots: list[Slot] = []
    current = start
    while current <= end:
        for cadence in cadences:
            if current.weekday() in cadence.weekdays:
                slots.append(Slot(date=current, platform=cadence.platform))
        current += timedelta(days=1)
    slots.sort(key=lambda s: (s.date, s.platform))
    return slots


def assign_topics(slots: list[Slot], topics: list[Topic]) -> list[Slot]:
    """Fill slots with topics, oldest slot first.

    A topic only fills a slot on its own platform when it has one; topics
    without a platform fill any slot. Topics already pinned to a scheduled
    date only fill that exact date. Each topic is used at most once.
    Input slots are not mutated; filled copies are returned.
    """
    ordered_slots = sorted(slots, key=lambda s: (s.date, s.platform))
    pool = sorted(topics, key=lambda t: t.id)
    used: set[str] = set()
    result: list[Slot] = []
    for slot in ordered_slots:
        chosen: Topic | None = None
        for topic in pool:
            if topic.id in used:
                continue
            if topic.platform and topic.platform != slot.platform:
                continue
            if topic.scheduled_date is not None and topic.scheduled_date != slot.date:
                continue
            chosen = topic
            break
        if chosen is None:
            result.append(slot)
        else:
            used.add(chosen.id)
            result.append(Slot(date=slot.date, platform=slot.platform, topic_id=chosen.id,
                               title=chosen.title, category=chosen.category))
    return result


def plan(cadences: list[PlatformCadence], library: TopicLibrary, start: date,
         weeks: int) -> list[Slot]:
    """Plan ``weeks`` weeks from ``start`` using idea/draft/scheduled topics.

    Published topics are excluded. Assigned topics are marked scheduled
    (with their slot date) in the library as a side effect.
    """
    if weeks < 1:
        raise ValueError("weeks must be >= 1")
    end = start + timedelta(days=7 * weeks - 1)
    slots = generate_slots(cadences, start, end)
    candidates = [t for t in library.all() if t.status is not TopicStatus.PUBLISHED]
    filled = assign_topics(slots, candidates)
    by_id = {t.id: t for t in candidates}
    for slot in filled:
        if slot.topic_id is not None:
            topic = by_id[slot.topic_id]
            if topic.status is not TopicStatus.SCHEDULED:
                topic.transition(TopicStatus.SCHEDULED, scheduled_date=slot.date)
            elif topic.scheduled_date != slot.date:
                topic.scheduled_date = slot.date
    return filled


def slots_for_week(slots: list[Slot], any_day: date) -> list[Slot]:
    monday = any_day - timedelta(days=any_day.weekday())
    sunday = monday + timedelta(days=6)
    return [s for s in slots if monday <= s.date <= sunday]


def slots_for_month(slots: list[Slot], year: int, month: int) -> list[Slot]:
    return [s for s in slots if s.date.year == year and s.date.month == month]
