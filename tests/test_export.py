import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner.export import (
    gap_report_markdown,
    month_plan_markdown,
    slots_to_csv,
    week_plan_markdown,
)
from content_calendar_planner.gaps import analyze
from content_calendar_planner.planner import Slot

SLOTS = [
    Slot(date(2026, 6, 1), "blog", topic_id="t1", title="Hello, World", category="tutorial"),
    Slot(date(2026, 6, 3), "blog"),
    Slot(date(2026, 6, 6), "video", topic_id="t2", title="Review | Special", category="review"),
    Slot(date(2026, 7, 1), "blog", topic_id="t3", title="July post", category="news"),
]


class CsvTests(unittest.TestCase):
    def test_csv_shape_and_quoting(self):
        text = slots_to_csv(SLOTS)
        lines = text.strip().split("\n")
        self.assertEqual(lines[0], "date,weekday,platform,topic_id,title,category,status")
        self.assertEqual(len(lines), 5)
        self.assertIn('2026-06-01,Mon,blog,t1,"Hello, World",tutorial,scheduled', lines[1])
        self.assertEqual(lines[2], "2026-06-03,Wed,blog,,,,empty")

    def test_csv_empty(self):
        self.assertEqual(slots_to_csv([]).strip(),
                         "date,weekday,platform,topic_id,title,category,status")


class MarkdownTests(unittest.TestCase):
    def test_week_plan(self):
        text = week_plan_markdown(SLOTS, date(2026, 6, 3))
        self.assertIn("# Week plan 2026-06-01 to 2026-06-07", text)
        self.assertIn("| 2026-06-01 | Mon | blog | Hello, World | tutorial |", text)
        self.assertIn("| 2026-06-03 | Wed | blog | (empty) | - |", text)
        self.assertIn("Review \\| Special", text)  # pipe escaped
        self.assertIn("Slots: 3 total, 2 filled, 1 empty.", text)
        self.assertIn("Children's Day", text)  # Jun 1 holiday listed
        self.assertNotIn("July post", text)

    def test_week_plan_without_holidays(self):
        text = week_plan_markdown(SLOTS, date(2026, 6, 3), include_holidays=False)
        self.assertNotIn("Holidays this week", text)

    def test_month_plan(self):
        text = month_plan_markdown(SLOTS, 2026, 6)
        self.assertIn("# Month plan 2026-06", text)
        self.assertIn("Slots: 3 total, 2 filled, 1 empty.", text)
        self.assertIn("- blog: 1", text)
        self.assertIn("- video: 1", text)
        self.assertIn("Father's Day", text)
        self.assertNotIn("July post", text)

    def test_gap_report_markdown(self):
        report = analyze(SLOTS, date(2026, 6, 1), date(2026, 6, 7),
                         expected_categories=["tutorial", "review", "news"])
        text = gap_report_markdown(report)
        self.assertIn("# Gap report 2026-06-01 to 2026-06-07", text)
        self.assertIn("fill rate 67%", text)
        self.assertIn("## Missing categories", text)
        self.assertIn("- news", text)


if __name__ == "__main__":
    unittest.main()
