import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner.gaps import analyze, category_shares
from content_calendar_planner.planner import Slot


def filled(day, platform="blog", category="tutorial", topic_id=None):
    return Slot(date=day, platform=platform, topic_id=topic_id or f"t-{day.isoformat()}-{platform}",
                title="T", category=category)


class GapTests(unittest.TestCase):
    def setUp(self):
        # Week of Mon 2026-06-01 .. Sun 2026-06-07. Blog slots Mon/Wed/Fri,
        # only Mon and Wed filled; video slot Sat empty.
        self.slots = [
            filled(date(2026, 6, 1), category="tutorial"),
            filled(date(2026, 6, 3), category="tutorial"),
            Slot(date(2026, 6, 5), platform="blog"),
            Slot(date(2026, 6, 6), platform="video"),
        ]
        self.report = analyze(self.slots, date(2026, 6, 1), date(2026, 6, 7),
                              expected_categories=["tutorial", "review", "news"])

    def test_counts_and_fill_rate(self):
        r = self.report
        self.assertEqual((r.total_days, r.total_slots, r.filled_slots, r.empty_slots), (7, 4, 2, 2))
        self.assertEqual(r.fill_rate, 0.5)

    def test_empty_and_silent_dates(self):
        r = self.report
        self.assertEqual(r.empty_dates, (date(2026, 6, 5), date(2026, 6, 6)))
        self.assertEqual(r.silent_dates, (date(2026, 6, 2), date(2026, 6, 4), date(2026, 6, 7)))

    def test_longest_silent_streak(self):
        # Filled on Jun 1 and 3; Jun 4-7 is a 4-day streak with nothing filled.
        self.assertEqual(self.report.longest_silent_streak, 4)

    def test_category_and_platform_breakdown(self):
        self.assertEqual(self.report.by_category, {"tutorial": 2})
        self.assertEqual(self.report.by_platform, {"blog": 2})
        self.assertEqual(category_shares(self.report), {"tutorial": 1.0})

    def test_missing_categories(self):
        self.assertEqual(self.report.missing_categories, ("review", "news"))
        self.assertEqual(self.report.imbalanced_categories, ())

    def test_imbalance_detection(self):
        slots = [filled(date(2026, 6, d), category="tutorial", topic_id=f"a{d}") for d in (1, 2, 3, 4, 5)]
        slots.append(filled(date(2026, 6, 6), category="review", topic_id="b1"))
        report = analyze(slots, date(2026, 6, 1), date(2026, 6, 7))
        # review share 1/6 < half of fair share (1/4) -> imbalanced.
        self.assertEqual(report.imbalanced_categories, ("review",))

    def test_empty_range_and_invalid_range(self):
        report = analyze([], date(2026, 6, 1), date(2026, 6, 3))
        self.assertEqual(report.fill_rate, 0.0)
        self.assertEqual(report.longest_silent_streak, 3)
        self.assertEqual(category_shares(report), {})
        with self.assertRaises(ValueError):
            analyze([], date(2026, 6, 3), date(2026, 6, 1))

    def test_slots_outside_range_ignored(self):
        slots = self.slots + [filled(date(2026, 7, 1), category="news")]
        report = analyze(slots, date(2026, 6, 1), date(2026, 6, 7))
        self.assertEqual(report.total_slots, 4)
        self.assertNotIn("news", report.by_category)


if __name__ == "__main__":
    unittest.main()
