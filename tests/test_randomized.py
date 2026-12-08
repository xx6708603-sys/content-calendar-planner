"""Randomized cross-checks against independent brute-force references.

Each test builds random inputs with a fixed seed and recomputes the expected
answer with a deliberately naive, separately written implementation, then
compares against the package code.
"""

import random
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner.gaps import analyze
from content_calendar_planner.holidays import holidays_for_year, nth_weekday_of_month
from content_calendar_planner.planner import PlatformCadence, Slot, assign_topics, generate_slots
from content_calendar_planner.topics import Topic

CATEGORIES = ["tutorial", "review", "news", "story"]
PLATFORMS = ["blog", "video", "social"]


def brute_nth_weekday(year, month, weekday, nth):
    days = []
    current = date(year, month, 1)
    while current.month == month:
        if current.weekday() == weekday:
            days.append(current)
        current += timedelta(days=1)
    return days[-1] if nth == -1 else days[nth - 1]


def brute_slots(cadences, start, end):
    expected = []
    current = start
    while current <= end:
        for cadence in cadences:
            if current.weekday() in cadence.weekdays:
                expected.append((current, cadence.platform))
        current += timedelta(days=1)
    return sorted(expected)


def brute_gap(slots, start, end, expected_categories):
    in_range = [s for s in slots if start <= s.date <= end]
    filled = [s for s in in_range if s.topic_id is not None]
    slot_dates = sorted({s.date for s in in_range})
    filled_dates = sorted({s.date for s in filled})
    empty_dates = [d for d in slot_dates if d not in filled_dates]
    silent = []
    streak = 0
    best = 0
    current = start
    while current <= end:
        if current not in slot_dates:
            silent.append(current)
        if current in filled_dates:
            streak = 0
        else:
            streak += 1
            best = max(best, streak)
        current += timedelta(days=1)
    by_cat = {}
    by_plat = {}
    for slot in filled:
        if slot.category:
            by_cat[slot.category] = by_cat.get(slot.category, 0) + 1
        by_plat[slot.platform] = by_plat.get(slot.platform, 0) + 1
    missing = [c for c in expected_categories if by_cat.get(c, 0) == 0]
    universe = expected_categories if expected_categories else list(by_cat)
    imbalanced = []
    if filled and len(universe) > 1:
        for cat in universe:
            count = by_cat.get(cat, 0)
            if count > 0 and count / len(filled) < (1.0 / len(universe)) / 2:
                imbalanced.append(cat)
    return {
        "total_slots": len(in_range),
        "filled_slots": len(filled),
        "empty_dates": tuple(empty_dates),
        "silent_dates": tuple(silent),
        "by_category": dict(sorted(by_cat.items())),
        "by_platform": dict(sorted(by_plat.items())),
        "missing": tuple(missing),
        "imbalanced": tuple(imbalanced),
        "streak": best,
    }


class RandomizedTests(unittest.TestCase):
    def test_nth_weekday_against_brute_force(self):
        rng = random.Random(20260601)
        for _ in range(300):
            year = rng.randint(1990, 2100)
            month = rng.randint(1, 12)
            weekday = rng.randint(0, 6)
            nth = rng.choice([1, 2, 3, 4, -1])
            self.assertEqual(nth_weekday_of_month(year, month, weekday, nth),
                             brute_nth_weekday(year, month, weekday, nth))

    def test_holiday_rule_dates_are_real_weekdays(self):
        for year in range(2024, 2031):
            names = {h.name: h.date for h in holidays_for_year(year)}
            self.assertEqual(names["Mother's Day"].weekday(), 6)
            self.assertEqual(names["Father's Day"].weekday(), 6)
            self.assertEqual(names["Black Friday"].weekday(), 4)
            self.assertEqual(names["Cyber Monday"].weekday(), 0)
            self.assertEqual(names["Black Friday"] - names["US Thanksgiving"], timedelta(days=1))

    def test_slot_generation_against_brute_force(self):
        rng = random.Random(42)
        for _ in range(60):
            cadences = []
            for platform in rng.sample(PLATFORMS, rng.randint(1, 3)):
                days = tuple(sorted(rng.sample(range(7), rng.randint(1, 7))))
                cadences.append(PlatformCadence(platform, days))
            start = date(2026, 1, 1) + timedelta(days=rng.randint(0, 300))
            end = start + timedelta(days=rng.randint(0, 60))
            got = sorted((s.date, s.platform) for s in generate_slots(cadences, start, end))
            self.assertEqual(got, brute_slots(cadences, start, end))

    def test_gap_analysis_against_brute_force(self):
        rng = random.Random(7)
        for _ in range(80):
            start = date(2026, 3, 2)
            end = start + timedelta(days=rng.randint(6, 40))
            slots = []
            for _ in range(rng.randint(0, 40)):
                day = start + timedelta(days=rng.randint(0, (end - start).days))
                platform = rng.choice(PLATFORMS)
                if rng.random() < 0.7:
                    slots.append(Slot(date=day, platform=platform,
                                      topic_id=f"t{rng.randint(0, 999)}",
                                      title="T", category=rng.choice(CATEGORIES)))
                else:
                    slots.append(Slot(date=day, platform=platform))
            expected_cats = rng.sample(CATEGORIES, rng.randint(0, 4))
            report = analyze(slots, start, end, expected_categories=expected_cats)
            brute = brute_gap(slots, start, end, expected_cats)
            self.assertEqual(report.total_slots, brute["total_slots"])
            self.assertEqual(report.filled_slots, brute["filled_slots"])
            self.assertEqual(report.empty_slots, brute["total_slots"] - brute["filled_slots"])
            self.assertEqual(report.empty_dates, brute["empty_dates"])
            self.assertEqual(report.silent_dates, brute["silent_dates"])
            self.assertEqual(report.by_category, brute["by_category"])
            self.assertEqual(report.by_platform, brute["by_platform"])
            self.assertEqual(report.missing_categories, brute["missing"])
            self.assertEqual(report.imbalanced_categories, brute["imbalanced"])
            self.assertEqual(report.longest_silent_streak, brute["streak"])

    def test_assignment_invariants_randomized(self):
        rng = random.Random(99)
        for _ in range(60):
            start = date(2026, 6, 1)
            cadences = [PlatformCadence(p, tuple(sorted(rng.sample(range(7), rng.randint(1, 4)))))
                        for p in PLATFORMS]
            slots = generate_slots(cadences, start, start + timedelta(days=27))
            topics = []
            for i in range(rng.randint(0, 25)):
                platform = rng.choice(PLATFORMS + [""])
                pinned = None
                status = "idea"
                if rng.random() < 0.3:
                    pinned = start + timedelta(days=rng.randint(0, 27))
                    status = "scheduled"
                topics.append(Topic(id=f"t{i:02d}", title=f"Topic {i}",
                                    category=rng.choice(CATEGORIES), platform=platform,
                                    status=status, scheduled_date=pinned))
            filled = assign_topics(slots, topics)
            by_id = {t.id: t for t in topics}
            used = [s.topic_id for s in filled if s.filled]
            self.assertEqual(len(used), len(set(used)))  # each topic at most once
            for slot in filled:
                if not slot.filled:
                    continue
                topic = by_id[slot.topic_id]
                if topic.platform:
                    self.assertEqual(topic.platform, slot.platform)
                if topic.scheduled_date is not None:
                    self.assertEqual(topic.scheduled_date, slot.date)
                self.assertEqual(slot.category, topic.category)
                self.assertEqual(slot.title, topic.title)
            # No unfilled slot could still accept an unused compatible topic.
            unused = [t for t in topics if t.id not in set(used)]
            for slot in filled:
                if slot.filled:
                    continue
                for topic in unused:
                    compatible = (not topic.platform or topic.platform == slot.platform) and \
                        (topic.scheduled_date is None or topic.scheduled_date == slot.date)
                    self.assertFalse(compatible)


if __name__ == "__main__":
    unittest.main()
