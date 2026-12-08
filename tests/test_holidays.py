import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from content_calendar_planner.holidays import (
    holidays_between,
    holidays_for_year,
    holidays_needing_prep,
    next_holiday,
    nth_weekday_of_month,
    prep_window,
    upcoming,
)


class NthWeekdayTests(unittest.TestCase):
    def test_mothers_day_2026(self):
        # Second Sunday of May 2026 is May 10.
        self.assertEqual(nth_weekday_of_month(2026, 5, 6, 2), date(2026, 5, 10))

    def test_fathers_day_2026(self):
        # Third Sunday of June 2026 is June 21.
        self.assertEqual(nth_weekday_of_month(2026, 6, 6, 3), date(2026, 6, 21))

    def test_thanksgiving_2026(self):
        # Fourth Thursday of November 2026 is Nov 26.
        self.assertEqual(nth_weekday_of_month(2026, 11, 3, 4), date(2026, 11, 26))

    def test_last_weekday(self):
        # Last Monday of May 2026 is May 25.
        self.assertEqual(nth_weekday_of_month(2026, 5, 0, -1), date(2026, 5, 25))
        # Last day of Dec 2026 is a Thursday; last Friday is Dec 25.
        self.assertEqual(nth_weekday_of_month(2026, 12, 4, -1), date(2026, 12, 25))

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            nth_weekday_of_month(2026, 5, 7, 1)
        with self.assertRaises(ValueError):
            nth_weekday_of_month(2026, 5, 0, 5)
        with self.assertRaises(ValueError):
            nth_weekday_of_month(2026, 5, 0, 0)


class HolidayCalendarTests(unittest.TestCase):
    def test_year_listing_sorted_and_complete(self):
        holidays = holidays_for_year(2026)
        self.assertEqual(len(holidays), 20)
        dates = [h.date for h in holidays]
        self.assertEqual(dates, sorted(dates))
        names = {h.name: h.date for h in holidays}
        self.assertEqual(names["Valentine's Day"], date(2026, 2, 14))
        self.assertEqual(names["Mother's Day"], date(2026, 5, 10))
        self.assertEqual(names["Black Friday"], date(2026, 11, 27))
        self.assertEqual(names["Cyber Monday"], date(2026, 11, 30))
        self.assertEqual(names["Singles' Day 11.11"], date(2026, 11, 11))

    def test_between_inclusive(self):
        found = holidays_between(date(2026, 11, 1), date(2026, 11, 30))
        self.assertEqual([h.name for h in found],
                         ["Singles' Day 11.11", "US Thanksgiving", "Black Friday", "Cyber Monday"])
        with self.assertRaises(ValueError):
            holidays_between(date(2026, 11, 30), date(2026, 11, 1))

    def test_upcoming(self):
        found = upcoming(date(2026, 6, 1), within_days=30)
        self.assertEqual([h.name for h in found],
                         ["Children's Day", "618 Shopping Festival", "Father's Day"])
        self.assertEqual(found[0].days_until(date(2026, 6, 1)), 0)
        with self.assertRaises(ValueError):
            upcoming(date(2026, 6, 1), within_days=-1)

    def test_next_holiday_rolls_into_next_year(self):
        self.assertEqual(next_holiday(date(2026, 12, 31)).name, "New Year's Eve")
        nxt = next_holiday(date(2027, 1, 1))
        self.assertEqual((nxt.name, nxt.date), ("New Year's Day", date(2027, 1, 1)))
        # After the last 2026 entry (Dec 31), next is 2027 New Year's Day.
        after = holidays_for_year(2026)[-1]
        self.assertEqual(next_holiday(date(2026, 12, 31)), after)

    def test_prep_window_and_needing_prep(self):
        mothers = [h for h in holidays_for_year(2026) if h.name == "Mother's Day"][0]
        self.assertEqual(prep_window(mothers), (date(2026, 4, 26), date(2026, 5, 10)))
        needing = holidays_needing_prep(date(2026, 4, 28))
        self.assertIn("Mother's Day", [h.name for h in needing])
        self.assertNotIn("Mother's Day", [h.name for h in holidays_needing_prep(date(2026, 4, 1))])


if __name__ == "__main__":
    unittest.main()
