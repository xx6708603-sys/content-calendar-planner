import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner.planner import (
    PlatformCadence,
    Slot,
    assign_topics,
    generate_slots,
    plan,
    slots_for_month,
    slots_for_week,
)
from content_calendar_planner.topics import Topic, TopicLibrary, TopicStatus


class CadenceTests(unittest.TestCase):
    def test_weekdays_deduped_and_sorted(self):
        cadence = PlatformCadence("blog", (4, 0, 0, 2))
        self.assertEqual(cadence.weekdays, (0, 2, 4))
        self.assertEqual(cadence.per_week, 3)

    def test_invalid_cadence(self):
        with self.assertRaises(ValueError):
            PlatformCadence("", (0,))
        with self.assertRaises(ValueError):
            PlatformCadence("blog", ())
        with self.assertRaises(ValueError):
            PlatformCadence("blog", (7,))

    def test_per_week_count_spreads(self):
        self.assertEqual(PlatformCadence.per_week_count("blog", 3).weekdays, (0, 2, 4))
        self.assertEqual(PlatformCadence.per_week_count("blog", 2).weekdays, (0, 3))
        self.assertEqual(PlatformCadence.per_week_count("blog", 7).per_week, 7)
        with self.assertRaises(ValueError):
            PlatformCadence.per_week_count("blog", 0)
        with self.assertRaises(ValueError):
            PlatformCadence.per_week_count("blog", 8)


class SlotGenerationTests(unittest.TestCase):
    def test_generate_slots(self):
        # 2026-06-01 is a Monday.
        cadences = [PlatformCadence("blog", (0, 2, 4)), PlatformCadence("video", (5,))]
        slots = generate_slots(cadences, date(2026, 6, 1), date(2026, 6, 7))
        self.assertEqual([(s.date.isoformat(), s.platform) for s in slots], [
            ("2026-06-01", "blog"),
            ("2026-06-03", "blog"),
            ("2026-06-05", "blog"),
            ("2026-06-06", "video"),
        ])
        self.assertTrue(all(not s.filled for s in slots))

    def test_generate_slots_rejects_reversed_range(self):
        with self.assertRaises(ValueError):
            generate_slots([], date(2026, 6, 7), date(2026, 6, 1))


class AssignmentTests(unittest.TestCase):
    def test_platform_and_date_pinning(self):
        slots = [Slot(date(2026, 6, 1), "blog"), Slot(date(2026, 6, 3), "blog"),
                 Slot(date(2026, 6, 6), "video")]
        topics = [
            Topic(id="v1", title="Video one", category="review", platform="video"),
            Topic(id="b1", title="Blog pinned", category="tutorial", platform="blog",
                  status="scheduled", scheduled_date=date(2026, 6, 3)),
            Topic(id="any", title="Any platform", category="news"),
        ]
        filled = assign_topics(slots, topics)
        by_date = {s.date: s for s in filled}
        self.assertEqual(by_date[date(2026, 6, 1)].topic_id, "any")
        self.assertEqual(by_date[date(2026, 6, 3)].topic_id, "b1")
        self.assertEqual(by_date[date(2026, 6, 6)].topic_id, "v1")
        # Original slots untouched.
        self.assertTrue(all(not s.filled for s in slots))

    def test_each_topic_used_once_and_empty_left(self):
        slots = [Slot(date(2026, 6, 1), "blog"), Slot(date(2026, 6, 2), "blog")]
        filled = assign_topics(slots, [Topic(id="only", title="One", category="c")])
        self.assertEqual([s.filled for s in filled], [True, False])


class PlanTests(unittest.TestCase):
    def test_plan_marks_topics_scheduled_and_skips_published(self):
        lib = TopicLibrary()
        lib.create("a", "Alpha", "tutorial", platform="blog")
        lib.create("b", "Beta", "review", platform="blog", status="draft")
        lib.create("old", "Old", "tutorial", platform="blog", status="scheduled",
                   scheduled_date=date(2026, 5, 1))
        lib.get("old").transition(TopicStatus.PUBLISHED)
        slots = plan([PlatformCadence.per_week_count("blog", 2)], lib, date(2026, 6, 1), weeks=1)
        self.assertEqual(len(slots), 2)
        self.assertEqual([s.topic_id for s in slots], ["a", "b"])
        self.assertEqual(lib.get("a").status, TopicStatus.SCHEDULED)
        self.assertEqual(lib.get("a").scheduled_date, date(2026, 6, 1))
        self.assertEqual(lib.get("b").scheduled_date, date(2026, 6, 4))

    def test_plan_rejects_zero_weeks(self):
        with self.assertRaises(ValueError):
            plan([], TopicLibrary(), date(2026, 6, 1), weeks=0)

    def test_week_and_month_filters(self):
        slots = [Slot(date(2026, 6, 1), "blog"), Slot(date(2026, 6, 8), "blog"),
                 Slot(date(2026, 7, 1), "blog")]
        self.assertEqual(len(slots_for_week(slots, date(2026, 6, 3))), 1)
        self.assertEqual(len(slots_for_week(slots, date(2026, 6, 8))), 1)
        self.assertEqual(len(slots_for_month(slots, 2026, 6)), 2)


if __name__ == "__main__":
    unittest.main()
